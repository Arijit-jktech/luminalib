# backend/src/app/services/ingestion_service.py

from src.app.infrastructure.llm.interface import ILLMProvider
from src.app.infrastructure.database.repository import BookRepository

class IngestionService:
    def __init__(self, llm_provider: ILLMProvider, book_repo: BookRepository):
        self.llm_provider = llm_provider
        self.book_repo = book_repo

    async def process_new_book(self, title: str, author: str, content: str):
        """
        Orchestrates the full ingestion flow:
        1. Generate embedding vector via Hugging Face.
        2. Save metadata and vector to pgvector via Repository.
        """
        # Step 1: Intelligence (Create the 'understanding' of the text)
        print(f"🧠 Generating embedding for: {title}")
        vector = await self.llm_provider.generate_embedding(content)
        
        # Step 2: Persistence (Save to 'memory')
        print(f"💾 Saving {title} to database...")
        new_book = self.book_repo.add_book(
            title=title,
            author=author,
            summary=content[:500], # Store a snippet as summary
            vector=vector
        )
        
        return new_book