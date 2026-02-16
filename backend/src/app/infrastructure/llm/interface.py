from abc import ABC, abstractmethod
from typing import List, Dict, Any

class ILLMProvider(ABC):
    """
    The Protocol for all LLM providers.
    Ensures that any adapter (HF, OpenAI, etc.) implements these core methods.
    """

    @abstractmethod
    async def generate_embedding(self, text: str) -> List[float]:
        """Converts a string of text into a vector (list of floats)."""
        pass

    @abstractmethod
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyzes the sentiment of a text block."""
        pass