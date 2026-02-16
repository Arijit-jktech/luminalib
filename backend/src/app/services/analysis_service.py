from src.app.infrastructure.llm.interface import ILLMProvider
import numpy as np

class AnalysisService:
    def __init__(self, llm_provider: ILLMProvider):
        self.llm_provider = llm_provider

    async def generate_emotional_arc(self, text: str, segments: int = 10):
        """
        Divide the book into N parts and analyze the sentiment of each.
        Returns a list of scores between -1 (negative) and 1 (positive).
        """
        # Simple split logic (in production, use sentence boundaries)
        chunk_size = len(text) // segments
        arc = []

        for i in range(segments):
            chunk = text[i * chunk_size : (i + 1) * chunk_size]
            result = await self.llm_provider.analyze_sentiment(chunk)
            
            # Convert label/score to a single float for the graph
            # e.g., 'POSITIVE' with 0.9 -> 0.9, 'NEGATIVE' with 0.8 -> -0.8
            base_score = result['score']
            final_score = base_score if result['label'] == 'POSITIVE' else -base_score
            arc.append(round(final_score, 2))

        return arc