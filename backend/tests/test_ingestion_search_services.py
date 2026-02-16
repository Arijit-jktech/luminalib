import pytest
from unittest.mock import Mock, AsyncMock

from src.app.services.ingestion_service import IngestionService
from src.app.services.search_service import SearchService


@pytest.mark.asyncio
async def test_ingestion_calls_repo_and_returns_book():
    llm = Mock()
    llm.generate_embedding = AsyncMock(return_value=[0.1] * 384)

    repo = Mock()
    fake_book = Mock(id=123)
    repo.add_book.return_value = fake_book

    svc = IngestionService(llm, repo)
    result = await svc.process_new_book("My Title", "An Author", "Some content to index")

    repo.add_book.assert_called_once()
    assert result.id == 123


@pytest.mark.asyncio
async def test_search_service_calls_repo_semantic_search():
    llm = Mock()
    llm.generate_embedding = AsyncMock(return_value=[0.1] * 384)

    repo = Mock()
    repo.semantic_search.return_value = [Mock(id=1, title="T1", author="A1", content_summary="S1")]

    svc = SearchService(llm, repo)
    results = await svc.find_books_by_concept("space travel", limit=2)

    llm.generate_embedding.assert_called_once_with("space travel")
    repo.semantic_search.assert_called_once()
    assert len(results) == 1
