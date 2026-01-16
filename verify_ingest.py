import asyncio
import uuid
import os
from sqlmodel import Session
from app.core.db import engine, init_db
from app.models.document import Document
from app.services.ingest import IngestService
from app.core.config import settings

async def main():
    # Ensure DB
    init_db()

    # Create dummy file
    doc_id = uuid.uuid4()
    filename = f"{doc_id}_test.txt"
    file_path = os.path.join(settings.DATA_STORAGE_PATH, filename)

    content = "AI is transforming software engineering. " * 50  # Enough for 1 chunk roughly? No, 50 * ~35 = 1750 chars. One chunk.
    with open(file_path, "w") as f:
        f.write(content)

    # Create DB record
    with Session(engine) as session:
        doc = Document(
            id=doc_id,
            source_type="upload",
            original_name="test.txt",
            content_type="text",
            language="en",
            file_path=file_path,
            provenance={}
        )
        session.add(doc)
        session.commit()

    # Run Ingest
    service = IngestService()
    await service.process_document(doc_id)

    # Verify
    print("Ingestion done. Checking vector DB...")
    from app.services.vector import VectorService
    vs = VectorService()
    print(f"Count: {vs.count()}")

if __name__ == "__main__":
    asyncio.run(main())
