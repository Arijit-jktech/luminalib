from typing import List, Dict, Any
from src.app.infrastructure.llm.interface import ILLMProvider


class MockLLMProvider(ILLMProvider):
    """Lightweight mock implementation of `ILLMProvider` for demos and CI.

    - `generate_embedding` produces a deterministic but cheap vector based on input text.
    - `analyze_sentiment` uses a tiny keyword heuristic to return a label and score.
    """

    def __init__(self, model_name: str = "mock", embedding_dim: int = 384):
        self.model_name = model_name
        self.embedding_dim = embedding_dim

    async def generate_embedding(self, text: str) -> List[float]:
        # Deterministic pseudo-embedding: uses the byte sum of the text
        seed = sum(bytearray(text.encode("utf-8"))) if text else 0
        vec = [(((seed + i) % 100) / 100.0) - 0.5 for i in range(self.embedding_dim)]
        return vec

    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        if not text:
            return {"label": "NEUTRAL", "score": 0.5}

        positive_words = {"good", "great", "happy", "love", "wonderful", "excellent", "positive"}
        negative_words = {"bad", "sad", "angry", "hate", "terrible", "awful", "negative"}

        tokens = {w.strip(".?,!\n\r").lower() for w in text.split()}
        pos = len(tokens & positive_words)
        neg = len(tokens & negative_words)

        if pos + neg == 0:
            score = 0.5
        else:
            score = pos / (pos + neg)

        if score > 0.55:
            label = "POSITIVE"
        elif score < 0.45:
            label = "NEGATIVE"
        else:
            label = "NEUTRAL"

        return {"label": label, "score": round(score, 2)}
