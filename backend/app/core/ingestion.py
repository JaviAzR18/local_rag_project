"""
ingestion.py — Document loading, chunking, embedding, and storing in ChromaDB.

This module handles the full ingestion pipeline:
1. Scan a directory for PDF and TXT files
2. Load documents using LangChain loaders
3. Split into chunks (500 chars, 50 overlap)
4. Generate embeddings with sentence-transformers (all-MiniLM-L6-v2)
5. Persist vectors in a local ChromaDB collection
"""

import os
import logging
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
COLLECTION_NAME = "rag_documents"

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Embedding function (shared singleton)
# ---------------------------------------------------------------------------

_embeddings = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """Return a cached HuggingFaceEmbeddings instance."""
    global _embeddings
    if _embeddings is None:
        logger.info("Loading embedding model: %s", EMBEDDING_MODEL)
        _embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return _embeddings

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def ingest_documents(docs_path: str) -> int:
    """
    Load, chunk, embed, and store all PDF/TXT files found in *docs_path*.

    Parameters
    ----------
    docs_path : str
        Path to the directory containing documents to ingest.

    Returns
    -------
    int
        Number of document chunks stored in the vector database.

    Raises
    ------
    FileNotFoundError
        If *docs_path* does not exist.
    ValueError
        If no supported files are found.
    """

    docs_dir = Path(docs_path)
    if not docs_dir.exists():
        raise FileNotFoundError(f"Documents directory not found: {docs_path}")

    # ------------------------------------------------------------------
    # 1. Discover files
    # ------------------------------------------------------------------
    pdf_files = list(docs_dir.glob("*.pdf"))
    txt_files = list(docs_dir.glob("*.txt"))
    all_files = pdf_files + txt_files

    if not all_files:
        raise ValueError(f"No PDF or TXT files found in {docs_path}")

    logger.info("Found %d file(s) to ingest: %s", len(all_files),
                [f.name for f in all_files])

    # ------------------------------------------------------------------
    # 2. Load documents
    # ------------------------------------------------------------------
    documents = []
    for file_path in pdf_files:
        try:
            loader = PyPDFLoader(str(file_path))
            documents.extend(loader.load())
            logger.info("Loaded PDF: %s", file_path.name)
        except Exception as exc:
            logger.warning("Failed to load PDF %s: %s", file_path.name, exc)

    for file_path in txt_files:
        try:
            loader = TextLoader(str(file_path), encoding="utf-8")
            documents.extend(loader.load())
            logger.info("Loaded TXT: %s", file_path.name)
        except Exception as exc:
            logger.warning("Failed to load TXT %s: %s", file_path.name, exc)

    if not documents:
        raise ValueError("All files failed to load — nothing to ingest.")

    # ------------------------------------------------------------------
    # 3. Split into chunks
    # ------------------------------------------------------------------
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(documents)
    logger.info("Split %d document(s) into %d chunk(s).", len(documents), len(chunks))

    # ------------------------------------------------------------------
    # 4. Embed and store in ChromaDB
    # ------------------------------------------------------------------
    embeddings = get_embeddings()
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PERSIST_DIR,
        collection_name=COLLECTION_NAME,
    )

    logger.info(
        "Stored %d chunks in ChromaDB at %s", len(chunks), CHROMA_PERSIST_DIR
    )
    return len(chunks)
