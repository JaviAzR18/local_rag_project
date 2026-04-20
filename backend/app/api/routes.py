"""
routes.py — API endpoints for the RAG pipeline.

Endpoints:
- GET  /health  — health check
- POST /upload  — upload PDF/TXT files and trigger ingestion
- POST /query   — ask a question over the ingested documents
"""

import os
import logging
from pathlib import Path
from typing import List

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.core.ingestion import ingest_documents
from app.core.retrieval import query_documents, reset_chain

logger = logging.getLogger(__name__)

router = APIRouter()

# Directory where uploaded documents are stored
DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "docs")

# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------


class QueryRequest(BaseModel):
    question: str


class SourceItem(BaseModel):
    content: str
    source: str


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceItem]


class UploadResponse(BaseModel):
    status: str
    files_uploaded: List[str]
    files_processed: int


class HealthResponse(BaseModel):
    status: str

# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Simple health check."""
    return HealthResponse(status="ok")


@router.post("/upload", response_model=UploadResponse)
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Accept one or more PDF/TXT files, save to the docs folder,
    and trigger the ingestion pipeline.
    """

    # Ensure the docs directory exists
    docs_path = Path(DOCS_DIR)
    docs_path.mkdir(parents=True, exist_ok=True)

    saved_files: List[str] = []

    for upload_file in files:
        # Validate file extension
        ext = Path(upload_file.filename).suffix.lower()
        if ext not in (".pdf", ".txt"):
            logger.warning("Skipped unsupported file: %s", upload_file.filename)
            continue

        # Save file to docs directory
        dest = docs_path / upload_file.filename
        try:
            content = await upload_file.read()
            with open(dest, "wb") as f:
                f.write(content)
            saved_files.append(upload_file.filename)
            logger.info("Saved file: %s", upload_file.filename)
        except Exception as exc:
            logger.error("Error saving file %s: %s", upload_file.filename, exc)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save file {upload_file.filename}: {exc}",
            )

    if not saved_files:
        raise HTTPException(
            status_code=400,
            detail="No valid PDF or TXT files were provided.",
        )

    # Run ingestion on the docs folder
    try:
        chunks_stored = ingest_documents(str(docs_path))
    except Exception as exc:
        logger.error("Ingestion failed: %s", exc)
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {exc}",
        )

    # Reset the retrieval chain so the next query picks up new documents
    reset_chain()

    return UploadResponse(
        status="ok",
        files_uploaded=saved_files,
        files_processed=chunks_stored,
    )


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Ask a question over the ingested documents.
    Returns the answer and supporting source chunks.
    """

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        result = query_documents(request.question)
    except RuntimeError as exc:
        logger.error("Query error: %s", exc)
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Unexpected query error: %s", exc)
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {exc}",
        )

    return QueryResponse(
        answer=result["answer"],
        sources=[SourceItem(**s) for s in result["sources"]],
    )
