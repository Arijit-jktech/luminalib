from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.app.infrastructure.llm.hf_adapter import HuggingFaceProvider
from src.app.infrastructure.llm.mock_provider import MockLLMProvider
from src.app.infrastructure.database.db_config import init_db, SessionLocal
from src.app.api.routes import router
import os
from src.app.core.logging_config import setup_logging, get_logger
from src.app.core.middleware import RequestTracerMiddleware
import logging

# configure logging early
setup_logging()
logger = get_logger(__name__)

# State management for the LLM
ml_models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Database & Extensions
    logger.info("🗄️ Initializing Database...")
    init_db()

    # Load the ML models on startup (can run in `mock` mode for demos)
    llm_mode = os.getenv("LLM_MODE", "mock").lower()
    if llm_mode == "mock":
        logger.info("🤖 Loading Mock LLM provider (fast demo mode)")
        ml_models["llm"] = MockLLMProvider(
            model_name="mock",
            embedding_dim=384
        )
    else:
        logger.info("🤖 Loading Hugging Face LLM and Embedding models... this may take a minute.")
        ml_models["llm"] = HuggingFaceProvider(
            model_name=os.getenv("LLM_MODEL_NAME", "distilbert-base-uncased"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        )
    yield
    # Clean up on shutdown
    ml_models.clear()

app = FastAPI(title="LuminaLib Core", lifespan=lifespan)

# Request tracing middleware (adds X-Request-ID, timings, and logs)
app.add_middleware(RequestTracerMiddleware)

# Enable CORS for browser requests from frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",      # Local development
        "http://localhost",            # Alternative local access
        "http://lumina_web:3000",      # Docker network (internal service-to-service)
        "http://lumina_web",           # Docker network fallback
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)

@app.get("/api/v1/health")
async def health_check():
    """Verify system is live and models are loaded."""
    if not ml_models.get("llm"):
        raise HTTPException(status_code=503, detail="Models not yet initialized")
    
    return {
        "status": "healthy",
        "intelligence_engine": "HuggingFace/Llama3",
        "database": "Connected"
    }

# Entrypoint for Docker
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)