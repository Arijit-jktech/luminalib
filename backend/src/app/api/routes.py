from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.app.infrastructure.database.db_config import SessionLocal
from src.app.infrastructure.database.repository import BookRepository
from src.app.infrastructure.llm.hf_adapter import HuggingFaceProvider
from src.app.infrastructure.llm.mock_provider import MockLLMProvider
from src.app.services.search_service import SearchService
from src.app.services.ingestion_service import IngestionService
from src.app.services.analysis_service import AnalysisService
import os
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1", tags=["books"])

# Dependency to get the DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Request/Response schemas
class BookIngestionRequest(BaseModel):
    title: str
    author: str
    content: str

class SearchRequest(BaseModel):
    query: str
    limit: int = 5

class AnalysisRequest(BaseModel):
    content: str
    segments: int = 10

# Initialize LLM provider (shared instance)
llm_provider = None

def get_llm_provider():
    global llm_provider
    if llm_provider is None:
        llm_mode = os.getenv("LLM_MODE", "mock").lower()
        if llm_mode == "mock":
            llm_provider = MockLLMProvider(model_name="mock", embedding_dim=384)
        else:
            llm_provider = HuggingFaceProvider(
                model_name=os.getenv("LLM_MODEL_NAME", "distilbert-base-uncased"),
                embedding_model=os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
            )
    return llm_provider


# Repository / Service dependencies
def get_book_repo(db: Session = Depends(get_db)) -> BookRepository:
    return BookRepository(db)

def get_ingestion_service(
    llm=Depends(get_llm_provider),
    repo: BookRepository = Depends(get_book_repo),
) -> IngestionService:
    return IngestionService(llm, repo)

def get_search_service(
    llm=Depends(get_llm_provider),
    repo: BookRepository = Depends(get_book_repo),
) -> SearchService:
    return SearchService(llm, repo)

def get_analysis_service(llm=Depends(get_llm_provider)) -> AnalysisService:
    return AnalysisService(llm)

# Routes
@router.post("/books/ingest")
async def ingest_book(
    request: BookIngestionRequest,
    service: IngestionService = Depends(get_ingestion_service),
):
    """Ingest a new book into the system."""
    try:
        result = await service.process_new_book(
            title=request.title,
            author=request.author,
            content=request.content,
        )

        return {
            "status": "success",
            "message": f"Book '{request.title}' ingested successfully",
            "book_id": result.id,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search")
async def search_books(
    request: SearchRequest,
    service: SearchService = Depends(get_search_service),
):
    """Search books by semantic concept."""
    try:
        results = await service.find_books_by_concept(request.query, limit=request.limit)

        return {
            "status": "success",
            "query": request.query,
            "results": [
                {
                    "id": book.id,
                    "title": book.title,
                    "author": book.author,
                    "content_summary": book.content_summary,
                }
                for book in results
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze")
async def analyze_sentiment(
    request: AnalysisRequest,
    service: AnalysisService = Depends(get_analysis_service),
):
    """Analyze emotional arc of text."""
    try:
        arc = await service.generate_emotional_arc(request.content, segments=request.segments)

        return {
            "status": "success",
            "emotional_arc": arc,
            "segments": request.segments,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
