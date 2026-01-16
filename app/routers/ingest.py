from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session
from uuid import UUID
from typing import Optional

from app.core.db import get_session
from app.models.document import Document
from app.schemas import IngestResponse
from app.services.file_storage import FileStorageService
from app.services.ingest import IngestService

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/", response_model=IngestResponse)
async def ingest_document(
    file: UploadFile = File(...),
    source_type: str = Form("upload"),
    background: bool = False,
    session: Session = Depends(get_session)
):
    # 1. Create Document Record
    doc = Document(
        source_type=source_type,
        original_name=file.filename,
        content_type=file.content_type or "text/plain",
        file_path="pending", # To be updated
        uploaded_by="user" # Placeholder
    )
    session.add(doc)
    session.commit()
    session.refresh(doc)

    # 2. Save File
    file_storage = FileStorageService()
    try:
        file_path = await file_storage.save_upload(file, doc.id)
        doc.file_path = file_path
        session.add(doc)
        session.commit()
    except Exception as e:
        session.delete(doc)
        session.commit()
        raise HTTPException(status_code=500, detail=f"Failed to save file: {e}")

    # 3. Process
    ingest_service = IngestService()

    if background:
        # We need to pass the logic to background tasks
        # But for now, since IngestService is async, we can't easily pass it to standard BackgroundTasks
        # which runs sync functions in threadpool, or async functions in event loop.
        # FastAPI BackgroundTasks supports async functions.
        pass # Not implementing background toggle for MVP simplicity unless needed

    try:
        await ingest_service.process_document(doc.id)
    except Exception as e:
        # In a real app we'd mark doc as failed
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")

    return IngestResponse(doc_id=doc.id, message="Document ingested successfully")
