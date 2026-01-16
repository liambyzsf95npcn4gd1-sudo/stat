from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.models.task import Task
from app.services.vector import VectorService
from app.services.llm.factory import get_llm_provider
import logging

logger = logging.getLogger(__name__)

class Reference(BaseModel):
    doc_id: str
    original_name: str
    snippet: str
    distance: float
    source_type: str

class SuggestionResponse(BaseModel):
    summary: str  # The generated text
    references: List[Reference]
    confidence_score: Optional[str] = "Unknown" # Extracted from text or heuristic

class RAGService:
    def __init__(self):
        self.vector_service = VectorService()
        self.llm_provider = get_llm_provider()

    async def get_suggestions(self, task: Task) -> SuggestionResponse:
        logger.info(f"Generating suggestions for task {task.id}")

        # 1. Embed Task
        query_text = f"{task.title}\n{task.description or ''}"
        query_embedding = await self.llm_provider.get_embedding(query_text)

        # 2. Retrieve
        # Get top 10 candidates
        results = await self.vector_service.query(query_embedding, n_results=10)

        if not results['ids'] or not results['ids'][0]:
            return SuggestionResponse(summary="No relevant knowledge found.", references=[])

        # Parse results
        # Chroma returns lists of lists (for multiple queries). We only have one query.
        ids = results['ids'][0]
        distances = results['distances'][0]
        metadatas = results['metadatas'][0]
        documents = results['documents'][0]

        references: List[Reference] = []
        context_parts = []

        # Select top 5 for context
        top_k = 5
        for i in range(min(len(ids), top_k)):
            ref = Reference(
                doc_id=metadatas[i].get("doc_id", "unknown"),
                original_name=metadatas[i].get("original_name", "unknown"),
                snippet=documents[i],
                distance=distances[i],
                source_type=metadatas[i].get("source_type", "unknown")
            )
            references.append(ref)
            context_parts.append(f"[{i+1}] (Source: {ref.original_name})\n{ref.snippet}\n")

        # 3. Construct Prompt
        context_str = "\n".join(context_parts)
        prompt = f"""You are an assistant that helps engineers solve tasks.
Context: the following documents are retrieved (each labeled from 1..{len(references)}).
Use only the information from these documents and common engineering knowledge.

Task: {task.title} — {task.description or 'No description'}

Documents:
{context_str}

Question: Provide a concise action plan (steps), relevant code snippets (if any), and references to source documents by label. Also output a 1-sentence confidence score and list the doc labels you used.
"""

        # 4. Generate
        generated_text = await self.llm_provider.generate_text(prompt, temperature=0.3)

        # 5. Return
        return SuggestionResponse(
            summary=generated_text,
            references=references,
            confidence_score="Check response for confidence."
        )
