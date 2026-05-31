import os
import shutil
import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import KnowledgeDocument, KnowledgeChunk
from app.schemas import KnowledgeDocOut, KnowledgeStats
from app.services.rag_engine import rag_engine
from app.config import KNOWLEDGE_DIR

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk.strip())
        start = end - overlap
        if start >= len(text):
            break
    return chunks


@router.post("/upload", response_model=KnowledgeDocOut)
async def upload_knowledge(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    ext = os.path.splitext(file.filename or "doc.pdf")[1] or ".pdf"
    unique_name = f"{uuid.uuid4()}{ext}"
    filepath = KNOWLEDGE_DIR / unique_name

    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    doc_type = "pdf" if ext.lower() == ".pdf" else "csv" if ext.lower() == ".csv" else "other"

    from app.services.pdf_extractor import PDFExtractor
    text = PDFExtractor.extract_text_safe(filepath)

    chunks = chunk_text(text)
    kd = KnowledgeDocument(
        filename=file.filename or unique_name,
        document_type=doc_type,
        chunk_count=len(chunks),
    )
    db.add(kd)
    db.commit()
    db.refresh(kd)

    for i, chunk in enumerate(chunks):
        kc = KnowledgeChunk(doc_id=kd.id, chunk_index=i, content=chunk)
        db.add(kc)
    db.commit()

    rag_engine.add_document_chunks(kd.id, chunks)

    return kd


@router.get("/", response_model=List[KnowledgeDocOut])
def list_knowledge(db: Session = Depends(get_db)):
    docs = db.query(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc()).all()
    return docs


@router.delete("/{doc_id}")
def delete_knowledge(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    db.query(KnowledgeChunk).filter(KnowledgeChunk.doc_id == doc_id).delete()
    db.delete(doc)
    db.commit()

    rag_engine.delete_document(doc_id)
    return {"status": "deleted", "id": doc_id}


@router.get("/{doc_id}/chunks")
def get_document_chunks(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    chunks = db.query(KnowledgeChunk).filter(KnowledgeChunk.doc_id == doc_id).order_by(KnowledgeChunk.chunk_index).all()
    return [
        {
            "id": c.id,
            "doc_id": c.doc_id,
            "chunk_index": c.chunk_index,
            "content": c.content,
            "embedding_id": c.embedding_id,
        }
        for c in chunks
    ]


@router.get("/stats", response_model=KnowledgeStats)
def knowledge_stats(db: Session = Depends(get_db)):
    docs = db.query(KnowledgeDocument).all()
    total_chunks = sum(d.chunk_count for d in docs)
    doc_types = {}
    for d in docs:
        doc_types[d.document_type] = doc_types.get(d.document_type, 0) + 1
    return KnowledgeStats(
        total_documents=len(docs),
        total_chunks=total_chunks,
        document_types=doc_types,
    )
