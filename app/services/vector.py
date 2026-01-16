import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from app.core.config import settings
import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging

logger = logging.getLogger(__name__)

class VectorService:
    _instance = None
    _client = None
    _collection = None
    _executor = ThreadPoolExecutor(max_workers=4)

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorService, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance

    def initialize(self):
        logger.info(f"Initializing VectorService at {settings.VECTOR_DB_PATH}")
        self._client = chromadb.PersistentClient(path=settings.VECTOR_DB_PATH)
        # Idempotent creation (get_or_create)
        self._collection = self._client.get_or_create_collection(
            name="knowledge_base",
            metadata={"hnsw:space": "cosine"} # cosine distance for semantic similarity
        )

    async def upsert_chunks(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]]
    ):
        """
        Upsert chunks into the vector database.
        Runs in a thread pool to avoid blocking the event loop.
        """
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            self._executor,
            self._upsert_sync,
            ids, embeddings, documents, metadatas
        )

    def _upsert_sync(self, ids, embeddings, documents, metadatas):
        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
        logger.info(f"Upserted {len(ids)} chunks.")

    async def query(
        self,
        embedding: List[float],
        n_results: int = 5,
        where: Optional[Dict] = None
    ) -> Dict:
        """
        Query the vector database.
        Returns the raw result from ChromaDB.
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self._executor,
            self._query_sync,
            embedding, n_results, where
        )

    def _query_sync(self, embedding, n_results, where):
        return self._collection.query(
            query_embeddings=[embedding],
            n_results=n_results,
            where=where
        )

    async def find_existing_hashes(self, hashes: List[str]) -> List[str]:
        """
        Check which of the provided hashes already exist in the DB.
        Returns a list of existing hashes.
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self._executor,
            self._find_existing_hashes_sync,
            hashes
        )

    def _find_existing_hashes_sync(self, hashes: List[str]) -> List[str]:
        if not hashes:
            return []

        # ChromaDB 'get' with where clause
        # Note: Chroma limits the size of $in query usually, but for 512 chunks it might be okay.
        # If too large, we might need to batch. For MVP, assume typical doc < 100 chunks.
        try:
            result = self._collection.get(
                where={"chunk_hash": {"$in": hashes}},
                include=["metadatas"]
            )

            existing = set()
            if result and result['metadatas']:
                for meta in result['metadatas']:
                    if meta and 'chunk_hash' in meta:
                        existing.add(meta['chunk_hash'])
            return list(existing)
        except Exception as e:
            logger.error(f"Error checking existing hashes: {e}")
            return []

    def count(self):
        return self._collection.count()
