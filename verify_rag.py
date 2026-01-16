import asyncio
from app.models.task import Task
from app.services.rag import RAGService
from app.core.config import settings

async def main():
    rag = RAGService()

    # Dummy Task
    task = Task(
        title="Implement AI Software Engineering",
        description="We need to transform software engineering using AI."
    )

    print("Getting suggestions...")
    response = await rag.get_suggestions(task)

    print("\n=== Summary ===")
    print(response.summary)
    print("\n=== References ===")
    for ref in response.references:
        print(f"- [{ref.doc_id}] {ref.original_name} (Dist: {ref.distance:.4f})")

if __name__ == "__main__":
    asyncio.run(main())
