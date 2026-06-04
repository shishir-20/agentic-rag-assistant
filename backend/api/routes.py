"""
api/routes.py
"""

import os
import shutil
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException
from api.schemas import ChatRequest, ChatResponse, UploadResponse, DocumentListResponse
from agents.supervisor_agent import run_supervisor
from ingestion.loader import load_document
from ingestion.chunker import chunk_document
from vectorstore.db import load_vector_store, clear_vector_store

router = APIRouter()

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


@router.get("/health")
def health():
    return {"status": "ok", "message": "Agentic RAG API is running"}


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = run_supervisor(request.question)
    citations = []
    if "citations" in result and result["citations"]:
        for c in result["citations"]:
            citations.append({
                "index": getattr(c, "index", 0),
                "title": getattr(c, "title", ""),
                "source": getattr(c, "source", ""),
                "snippet": getattr(c, "snippet", ""),
                "type": getattr(c, "type", "local"),
            })
    return ChatResponse(
        answer=result.get("answer", "No answer generated."),
        status=result.get("status", "success"),
        citations=citations,
        web_search_used=result.get("web_search_used", False),
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Only PDF and DOCX are supported."
        )

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        document = load_document(tmp_path)
        document.metadata["title"] = file.filename
        document.metadata["source"] = file.filename

        chunks = chunk_document(document)
        if not chunks:
            raise HTTPException(status_code=422, detail="Document produced no text chunks.")

        db = load_vector_store()
        texts = [c.page_content for c in chunks]
        metadatas = [c.metadata for c in chunks]
        db.add_texts(texts=texts, metadatas=metadatas)

        print(f"[upload] ✅ {file.filename} → {len(chunks)} chunks added")

        return UploadResponse(
            filename=file.filename,
            chunks=len(chunks),
            message=f"✅ '{file.filename}' ingested successfully ({len(chunks)} chunks).",
            status="success",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
    finally:
        os.unlink(tmp_path)


@router.get("/documents", response_model=DocumentListResponse)
def list_documents():
    try:
        db = load_vector_store()
        data = db.get()
        metadatas = data.get("metadatas", [])
        seen = {}
        for m in metadatas:
            title = m.get("title", "Unknown")
            if title not in seen:
                seen[title] = {"title": title, "source": m.get("source", ""), "chunks": 0}
            seen[title]["chunks"] += 1
        return DocumentListResponse(documents=list(seen.values()), total=len(seen))
    except Exception:
        return DocumentListResponse(documents=[], total=0)


@router.delete("/documents")
def clear_documents():
    try:
        clear_vector_store()
        return {"status": "success", "message": "All documents cleared."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))