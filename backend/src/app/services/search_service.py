from src.app.infrastructure.llm.interface import ILLMProvider
from src.app.infrastructure.database.repository import BookRepository

class SearchService:
    def __init__(self, llm_provider: ILLMProvider, book_repo: BookRepository):
        self.llm_provider = llm_provider
        self.book_repo = book_repo

    async def find_books_by_concept(self, query_text: str, limit: int = 5):
        """
        Flow:
        1. Convert search phrase (e.g., 'stories about space') into a vector.
        2. Query pgvector for the closest matches using cosine similarity.
        """
        print(f"🔍 Searching for concept: '{query_text}'")
        
        # Step 1: Vectorize the query
        query_vector = await self.llm_provider.generate_embedding(query_text)
        
        # Step 2: Perform vector search in the DB
        results = self.book_repo.semantic_search(query_vector, limit=limit)
        
        return results