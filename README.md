# 📚 Private Local RAG: ChatBot with Your PDF Documents

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B.svg)](https://streamlit.io/)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-orange.svg)](https://ollama.com/)
[![LangChain](https://img.shields.io/badge/LangChain-v0.3-1C3C3C.svg)](https://langchain.com/)

A secondary-brain system that allows you to chat with your personal documents (PDFs, TXT) entirely offline. Built with **FastAPI**, **Streamlit**, and **LangChain**, powered by **Ollama**.

---

## ✨ Features

- **🔒 100% Private:** No API keys required. Your documents never leave your machine.
- **📄 Multi-Format Support:** Seamlessly ingest and query PDF and TXT files.
- **🔍 Semantic Search:** Powered by ChromaDB and `sentence-transformers` for highly relevant context retrieval.
- **💬 Conversational UI:** Clean, modern Streamlit interface with chat history.
- **📍 Source Attribution:** View exactly which document sections were used to generate each answer.
- **⚡ Fast Setup:** Automated batch scripts for Windows environments.

---

## 🛠️ Tech Stack

- **Large Language Model:** [Ollama](https://ollama.com/) (Default: `phi3`)
- **Embeddings:** HuggingFace `all-MiniLM-L6-v2`
- **Vector Store:** [ChromaDB](https://www.trychroma.com/)
- **Orchestration:** [LangChain](https://python.langchain.com/)
- **Backend API:** [FastAPI](https://fastapi.tiangolo.com/)
- **Frontend UI:** [Streamlit](https://streamlit.io/)

---

## 🚀 Getting Started

### 📋 Prerequisites

1. **Python 3.10+** installed.
2. **Ollama** installed and running.
   - Download from [ollama.com](https://ollama.com/).
   - Pull the default model:
     ```bash
     ollama pull phi3
     ```

### ⚙️ Installation & Setup (Windows)

The project includes automation scripts to simplify the setup:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/rag-project.git
   cd rag-project
   ```

2. **Run the Setup Script:**
   Double-click `setup.bat` or run:
   ```cmd
   .\setup.bat
   ```
   *This will create a virtual environment and install all backend/frontend dependencies.*

### 🏃 Running the Application

1. **Start the System:**
   Double-click `run.bat` or run:
   ```cmd
   .\run.bat
   ```
2. **Access the Interfaces:**
   - **Frontend UI:** `http://localhost:8501`
   - **Backend API Docs:** `http://localhost:8000/docs`

---

## 📖 Usage Guide

1. **Upload:** Use the sidebar to upload your PDF or TXT documents.
2. **Ingest:** Click "Upload & Ingest". The system will chunk, embed, and store your data in the local vector database.
3. **Chat:** Ask questions about your documents in the chat interface.
4. **Inspect:** Expand "View sources" under any response to verify the information.

---

## 📂 Project Structure

```text
rag_project/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routes & schemas
│   │   ├── core/           # RAG logic (ingestion & retrieval)
│   │   └── main.py         # App entrypoint & CORS config
│   ├── chroma_db/          # Persistent vector storage (local)
│   ├── docs/               # Uploaded source documents
│   └── requirements.txt    # Backend dependencies
├── frontend/
│   └── streamlit_app.py    # Streamlit UI implementation
├── setup.bat               # Automated environment setup
├── run.bat                 # Multi-process launch script
└── README.md
```

---

## 🔧 Configuration

By default, the system uses `phi3`. You can switch models by setting the `OLLAMA_MODEL` environment variable in your terminal before running the app:

```cmd
set OLLAMA_MODEL=llama3
.\run.bat
```

---

## 🔐 Security Note

This project is designed for local use. 

While FastAPI is used for the backend, it is configured with open CORS for local development. If deploying to a network, ensure proper auth and firewall settings are implemented.

---
