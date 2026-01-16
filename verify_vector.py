import asyncio
from app.services.vector import VectorService
from app.services.llm.factory import get_llm_provider

async def main():
    vs = VectorService()
    llm = get_llm_provider()

    text = "This is a test document about Python."
    embedding = await llm.get_embedding(text)

    # Upsert
    print("Upserting...")
    await vs.upsert_chunks(
        ids=["test_1"],
        embeddings=[embedding],
        documents=[text],
        metadatas=[{"source": "test"}]
    )

    # Count
    count = vs.count()
    print(f"Count in DB: {count}")

    # Query
    print("Querying...")
    query_emb = await llm.get_embedding("Python test")
    results = await vs.query(query_emb, n_results=1)
    print(f"Results: {results}")

if __name__ == "__main__":
    asyncio.run(main())
