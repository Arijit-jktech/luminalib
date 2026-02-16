import pytest

from src.app.infrastructure.llm.mock_provider import MockLLMProvider
from src.app.services.analysis_service import AnalysisService


@pytest.mark.asyncio
async def test_generate_emotional_arc_length_and_range():
    llm = MockLLMProvider()
    service = AnalysisService(llm)

    text = "I love this product. It is great. Sometimes it's awful, though."
    segments = 6
    arc = await service.generate_emotional_arc(text, segments=segments)

    assert isinstance(arc, list)
    assert len(arc) == segments
    for value in arc:
        assert -1.0 <= value <= 1.0
