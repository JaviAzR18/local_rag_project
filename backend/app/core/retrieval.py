"""
retrieval.py — Vector search and LangChain RAG chain.

This module:
1. Loads the persisted ChromaDB vector store
2. Creates a retriever (k=4 most relevant chunks)
3. Connects to Ollama (Llama 3) via LangChain
4. Builds a RetrievalQA chain with a custom prompt
5. Exposes `query_documents(question)` for the API layer
"""

import os
import logging

from langchain_chroma import Chroma
from langchain_ollama import ChatOllama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

from app.core.ingestion import get_embeddings, CHROMA_PERSIST_DIR, COLLECTION_NAME

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Custom prompt template
# ---------------------------------------------------------------------------

_PROMPT_TEMPLATE = """You are a helpful assistant that answers questions based
only on the provided context. Follow these rules strictly:

1. Answer ONLY based on the context below. Do NOT use any outside knowledge.
2. If the context does not contain enough information to answer, reply exactly:
   "I don't know based on the provided documents."
3. Be concise and factual.

Context:
{context}

Question: {question}

Answer:"""

QA_PROMPT = PromptTemplate(
    template=_PROMPT_TEMPLATE,
    input_variables=["context", "question"],
)

# ---------------------------------------------------------------------------
# Chain builder (lazy-initialized singleton)
# ---------------------------------------------------------------------------

_qa_chain = None


def _build_chain() -> RetrievalQA:
    """Build and return the RetrievalQA chain."""

    # Load the persisted vector store
    embeddings = get_embeddings()
    vectorstore = Chroma(
        persist_directory=CHROMA_PERSIST_DIR,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
    )

    # Create a retriever that fetches the 4 most relevant chunks
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4},
    )

    # Connect to local Ollama instance
    model_name = os.getenv("OLLAMA_MODEL", "phi3")
    llm = ChatOllama(
        model=model_name,
        temperature=0,
    )

    # Build the RetrievalQA chain
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": QA_PROMPT},
    )

    logger.info("RetrievalQA chain built successfully.")
    return chain

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def query_documents(question: str) -> dict:
    """
    Run a question through the RAG chain and return the answer with sources.

    Parameters
    ----------
    question : str
        The user's question.

    Returns
    -------
    dict
        {
            "answer": str,
            "sources": [{"content": str, "source": str}, ...]
        }

    Raises
    ------
    RuntimeError
        If the chain fails (e.g. Ollama is not running, no documents ingested).
    """

    global _qa_chain
    if _qa_chain is None:
        _qa_chain = _build_chain()

    try:
        result = _qa_chain.invoke({"query": question})
    except Exception as exc:
        logger.error("RAG chain error: %s", exc)
        if "10061" in str(exc) or "Connection refused" in str(exc):
            raise RuntimeError(
                "Failed to connect to Ollama. Please ensure Ollama is running (`ollama serve`) "
                "and the model is pulled (`ollama pull llama3`)."
            ) from exc
        raise RuntimeError(f"Failed to query documents: {exc}") from exc

    # Extract and format source documents
    sources = []
    for doc in result.get("source_documents", []):
        sources.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
        })

    return {
        "answer": result.get("result", "No answer generated."),
        "sources": sources,
    }


def reset_chain() -> None:
    """Force the chain to be rebuilt on the next query (e.g. after new ingestion)."""
    global _qa_chain
    _qa_chain = None
    logger.info("RAG chain reset — will be rebuilt on next query.")
