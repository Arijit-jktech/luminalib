import asyncio
from src.app.infrastructure.database.db_config import SessionLocal, init_db
from src.app.infrastructure.database.repository import BookRepository
from src.app.infrastructure.llm.hf_adapter import HuggingFaceProvider
from src.app.infrastructure.llm.mock_provider import MockLLMProvider
import os

async def seed():
    print("🌱 Seeding MVP Data...")
    init_db()
    db = SessionLocal()
    repo = BookRepository(db)
    
    # Initialize the "Brain". Use mock provider by default for local/demo to avoid
    # downloading large model weights. Set environment variable `LLM_MODE=prod`
    # or `LLM_MODE=hf` to force Hugging Face providers.
    llm_mode = os.getenv("LLM_MODE", "mock").lower()
    if llm_mode in ("mock", "demo"):
        print("🤖 Using MockLLMProvider for demo seeding (no large downloads)")
        hf = MockLLMProvider(model_name="mock", embedding_dim=384)
    else:
        print("🤖 Using HuggingFaceProvider for seeding (may download models)")
        hf = HuggingFaceProvider(
            model_name=os.getenv("LLM_MODEL_NAME", "distilbert-base-uncased"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        )

    books = [
        {"title": "The Cosmic Horizon", "author": "A. Star", "content": "A deep dive into black holes, gravity, and the edge of the observable universe."},
        {"title": "Shadows of the Mind", "author": "E. P. Lore", "content": "A psychological thriller exploring the depths of human consciousness and forgotten memories."},
        {"title": "The Green Revolution", "author": "G. Earth", "content": "A guide to sustainable living, botany, and how plants communicate through root networks."}
    ]

    for b in books:
        vector = await hf.generate_embedding(b['content'])
        repo.add_book(b['title'], b['author'], b['content'], vector)
    
    db.close()
    print("✅ Seed complete. Your Library is now 'Smart'.")

if __name__ == "__main__":
    asyncio.run(seed())