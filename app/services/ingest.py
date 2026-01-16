import uuid
import hashlib
from typing import List, Dict, Any
from sqlmodel import Session, select
from app.core.db import engine
from app.models.document import Document
from app.services.file_storage import FileStorageService
from app.services.vector import VectorService
from app.services.llm.factory import get_llm_provider
import logging

logger = logging.getLogger(__name__)

class IngestService:
    def __init__(self):
        self.vector_service = VectorService()
        self.llm_provider = get_llm_provider()

    async def process_document(self, doc_id: uuid.UUID):
        """
        Full ingestion pipeline for a document:
        Read -> Chunk -> Embed -> Store
        """
        logger.info(f"Processing document {doc_id}")

        # 1. Fetch metadata and file path from DB
        with Session(engine) as session:
            doc = session.get(Document, doc_id)
            if not doc:
                raise ValueError(f"Document {doc_id} not found")
            file_path = doc.file_path
            doc_metadata = {
                "doc_id": str(doc.id),
                "source_type": doc.source_type,
                "original_name": doc.original_name,
                "created_at": str(doc.created_at)
            }

        # 2. Read text
        try:
            text = await FileStorageService.read_file(file_path)
        except Exception as e:
            logger.error(f"Failed to read file {file_path}: {e}")
            raise

        # 3. Chunk text
        chunks = self._chunk_text(text)
        logger.info(f"Generated {len(chunks)} chunks for document {doc_id}")

        # 4. Embed and Prepare for Vector DB
        ids = []
        embeddings = []
        documents_list = []
        metadatas = []

        # Pre-calculate hashes to check for duplicates
        chunk_hashes = [hashlib.sha256(c.encode()).hexdigest() for c in chunks]
        existing_hashes = set(await self.vector_service.find_existing_hashes(chunk_hashes))

        skipped_count = 0

        for i, chunk_text in enumerate(chunks):
            ch_hash = chunk_hashes[i]

            # Deduplication: Skip if content already exists in the KB
            if ch_hash in existing_hashes:
                skipped_count += 1
                continue

            # Create a deterministic chunk ID based on doc_id and index
            chunk_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{doc_id}_chunk_{i}"))

            # Metadata
            meta = doc_metadata.copy()
            meta["chunk_index"] = i
            meta["chunk_hash"] = ch_hash

            # Embed
            embedding = await self.llm_provider.get_embedding(chunk_text)

            ids.append(chunk_id)
            embeddings.append(embedding)
            documents_list.append(chunk_text)
            metadatas.append(meta)

        # 5. Upsert to Vector DB
        if ids:
            await self.vector_service.upsert_chunks(
                ids=ids,
                embeddings=embeddings,
                documents=documents_list,
                metadatas=metadatas
            )

        logger.info(f"Ingested document {doc_id}. Added {len(ids)} chunks. Skipped {skipped_count} duplicates.")

    def _chunk_text(self, text: str, chunk_size: int = 2000, overlap: int = 200) -> List[str]:
        """
        Simple overlapping character-based chunker.
        Approx 500 tokens ~ 2000 chars.
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)

            # Move start forward, respecting overlap
            start += (chunk_size - overlap)

        return chunks
