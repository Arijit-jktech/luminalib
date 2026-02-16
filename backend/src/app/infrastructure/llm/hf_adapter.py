import torch
from typing import List, Dict, Any
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
from sentence_transformers import SentenceTransformer
from src.app.infrastructure.llm.interface import ILLMProvider

class HuggingFaceProvider(ILLMProvider):
    def __init__(self, model_name: str, embedding_model: str):
        # 1. Initialize Embedding Model (for Semantic Search)
        self.encoder = SentenceTransformer(embedding_model)
        
        # 2. Initialize Llama 3 (for Sentiment Analysis)
        # Using 4-bit quantization for local efficiency if available
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = pipeline(
            "sentiment-analysis",
            model=model_name,
            device_map="auto",
            torch_dtype=torch.float16
        )

    async def generate_embedding(self, text: str) -> List[float]:
        # Converts text into a 768 or 1024-dimension vector
        embedding = self.encoder.encode(text)
        return embedding.tolist()

    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        # Uses Llama 3 to determine if text is positive/negative/neutral
        result = self.model(text[:512]) # Truncate for performance
        return {"label": result[0]['label'], "score": result[0]['score']}