import asyncio
import uuid
import os
import shutil
from app.core.config import settings
from app.models.task import Task
from app.services.ingest import IngestService
from app.services.rag import RAGService
from app.core.db import init_db, engine
from sqlmodel import Session

async def main():
    print(f"Running in mode: {settings.LLM_PROVIDER}")

    init_db()

    # 1. Ingest Data (First Pass)
    ingest = IngestService()

    content = "This is a unique piece of knowledge that should be deduplicated." * 10

    # Doc 1
    doc_id_1 = uuid.uuid4()
    filename_1 = f"doc_{doc_id_1}.txt"
    file_path_1 = os.path.join(settings.DATA_STORAGE_PATH, filename_1)
    with open(file_path_1, "w") as f:
        f.write(content)

    from app.models.document import Document
    with Session(engine) as session:
        doc1 = Document(
            id=doc_id_1,
            source_type="upload",
            original_name="doc1.txt",
            content_type="text/plain",
            language="en",
            file_path=file_path_1,
            provenance={}
        )
        session.add(doc1)
        session.commit()

    print(f"Ingesting Doc 1 {doc_id_1}...")
    await ingest.process_document(doc_id_1)

    # Check count
    from app.services.vector import VectorService
    vs = VectorService()
    count_1 = vs.count()
    print(f"Vector DB Count after Doc 1: {count_1}")

    # Doc 2 (Identical Content)
    doc_id_2 = uuid.uuid4()
    filename_2 = f"doc_{doc_id_2}.txt"
    file_path_2 = os.path.join(settings.DATA_STORAGE_PATH, filename_2)
    with open(file_path_2, "w") as f:
        f.write(content)

    with Session(engine) as session:
        doc2 = Document(
            id=doc_id_2,
            source_type="upload",
            original_name="doc2.txt", # Different name
            content_type="text/plain",
            language="en",
            file_path=file_path_2,
            provenance={}
        )
        session.add(doc2)
        session.commit()

    print(f"Ingesting Doc 2 {doc_id_2} (Duplicate Content)...")
    await ingest.process_document(doc_id_2)

    count_2 = vs.count()
    print(f"Vector DB Count after Doc 2: {count_2}")

    if count_2 == count_1:
        print("[SUCCESS] Deduplication working (count did not increase).")
    else:
        print(f"[FAILURE] Deduplication failed (count increased from {count_1} to {count_2}).")

    # RAG Test
    task = Task(id=uuid.uuid4(), title="Test Task", description="Need unique knowledge.")
    rag = RAGService()
    response = await rag.get_suggestions(task)
    print("RAG Refs:", [r.original_name for r in response.references])

if __name__ == "__main__":
    asyncio.run(main())
