import asyncio
from app.services.llm.factory import get_llm_provider
from app.core.config import settings

async def main():
    print(f"Testing with provider: {settings.LLM_PROVIDER}")
    provider = get_llm_provider()

    # Test embedding
    text = "Hello world"
    emb = await provider.get_embedding(text)
    print(f"Embedding length: {len(emb)}")
    print(f"Embedding sample: {emb[:5]}")

    # Test generation
    res = await provider.generate_text("Say hi")
    print(f"Generation result: {res}")

if __name__ == "__main__":
    asyncio.run(main())
