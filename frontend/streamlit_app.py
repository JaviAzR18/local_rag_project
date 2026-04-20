"""
streamlit_app.py — Single-file Streamlit frontend for the Local RAG Pipeline.

Layout:
- Sidebar: document upload panel
- Main area: conversational chat interface with source display
"""

import streamlit as st
import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

API_BASE_URL = "http://localhost:8000"

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="📚 Local RAG Chat",
    page_icon="📚",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_docs" not in st.session_state:
    st.session_state.total_docs = 0

# ---------------------------------------------------------------------------
# Helper: check backend health
# ---------------------------------------------------------------------------


def backend_is_healthy() -> bool:
    """Return True if the backend /health endpoint responds OK."""
    try:
        resp = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return resp.status_code == 200
    except requests.ConnectionError:
        return False


# ---------------------------------------------------------------------------
# Sidebar — Upload Panel
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("📁 Document Upload")

    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )

    if st.button("Upload & Ingest", type="primary", disabled=not uploaded_files):
        if not backend_is_healthy():
            st.error(
                "❌ Backend is unreachable. Make sure the FastAPI server is running "
                "at http://localhost:8000"
            )
        else:
            with st.spinner("Uploading and ingesting documents..."):
                try:
                    # Build multipart form data
                    files_payload = [
                        ("files", (f.name, f.getvalue(), f.type or "application/octet-stream"))
                        for f in uploaded_files
                    ]
                    resp = requests.post(
                        f"{API_BASE_URL}/upload",
                        files=files_payload,
                        timeout=300,  # ingestion can take a while
                    )

                    if resp.status_code == 200:
                        data = resp.json()
                        st.success(
                            f"✅ Uploaded {len(data['files_uploaded'])} file(s) — "
                            f"{data['files_processed']} chunks processed."
                        )
                        st.session_state.total_docs += len(data["files_uploaded"])
                    else:
                        st.error(f"❌ Upload failed: {resp.json().get('detail', resp.text)}")
                except requests.ConnectionError:
                    st.error("❌ Could not connect to the backend.")
                except Exception as exc:
                    st.error(f"❌ Unexpected error: {exc}")

    st.divider()
    st.metric("Documents Ingested", st.session_state.total_docs)

# ---------------------------------------------------------------------------
# Main area — Chat Interface
# ---------------------------------------------------------------------------

st.title("📚 Local RAG Chat")
st.caption("Ask questions about your uploaded documents. Everything runs locally.")

# Render conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

        # Show sources for assistant messages
        if msg["role"] == "assistant" and msg.get("sources"):
            sources = msg["sources"]
            with st.expander(f"View sources ({len(sources)})"):
                for src in sources:
                    st.markdown(f"**{src['source']}**")
                    st.caption(src["content"])

# Chat input
user_input = st.chat_input("Ask something about your documents...")

if user_input:
    # Append and render user message
    st.session_state.messages.append(
        {"role": "user", "content": user_input, "sources": []}
    )
    with st.chat_message("user"):
        st.markdown(user_input)

    # Query the backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                resp = requests.post(
                    f"{API_BASE_URL}/query",
                    json={"question": user_input},
                    timeout=120,
                )

                if resp.status_code == 200:
                    data = resp.json()
                    answer = data["answer"]
                    sources = data.get("sources", [])
                else:
                    answer = f"⚠️ Backend error: {resp.json().get('detail', resp.text)}"
                    sources = []

            except requests.ConnectionError:
                answer = (
                    "❌ Could not connect to the backend. "
                    "Make sure the FastAPI server is running at http://localhost:8000"
                )
                sources = []
            except Exception as exc:
                answer = f"❌ Unexpected error: {exc}"
                sources = []

        # Display the answer
        st.markdown(answer)

        # Display sources
        if sources:
            with st.expander(f"View sources ({len(sources)})"):
                for src in sources:
                    st.markdown(f"**{src['source']}**")
                    st.caption(src["content"])

    # Append assistant message to history
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
