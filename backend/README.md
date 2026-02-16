# 🧠 LuminaLib Backend

FastAPI-based backend for LuminaLib intelligent library system.

## Overview

The backend provides:
- **REST API** for semantic search, ingestion, and analysis
- **Intelligence Engine** powered by Llama 3 and HuggingFace
- **Vector Database** with PostgreSQL + pgvector
- **Service Layer** following Clean Architecture principles

---

## Project Structure

```
backend/
├── src/
│   └── app/
│       ├── api/                      # API routes
│       │   ├── __init__.py
│       │   └── routes.py             # All endpoints
│       ├── core/                     # Business logic
│       ├── infrastructure/           # External services
│       │   ├── database/
│       │   │   ├── db_config.py     # DB setup
│       │   │   ├── models.py        # SQLAlchemy models
│       │   │   └── repository.py    # Data access layer
│       │   └── llm/
│       │       ├── interface.py     # ILLMProvider contract
│       │       └── hf_adapter.py    # HuggingFace implementation
│       ├── services/                 # Business logic
│       │   ├── ingestion_service.py  # Book ingestion
│       │   ├── search_service.py     # Semantic search
│       │   └── analysis_service.py   # Sentiment analysis
│       └── repositories/            # Data access
├── main.py                           # Application entry
├── seed_data.py                      # Sample data
├── requirements.txt                  # Python dependencies
├── Dockerfile                        # Container definition
└── docs/
    └── CONTRACTS.md                 # API contracts
```

---

## Setup

### Local Development

```bash
# Install Python 3.11
python3.11 -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp ../.env .env.local  # or create manually

# Run locally
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Using Docker (Multi-Stage Build)

**Development Mode** (with reload):
```bash
# Build development image
docker build --target development -t lumina_api:dev ./backend

# Run development container
docker run -p 8000:8000 \
  -v ./backend/src:/app/src \
  -e DATABASE_URL=postgresql://user:password@localhost:5432/lumina_db \
  -e HF_TOKEN=your_token \
  lumina_api:dev
```

**Production Mode** (optimized, multi-worker):
```bash
# Build production image (~40% smaller)
docker build --target production -t lumina_api:prod ./backend

# Run production container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:password@localhost:5432/lumina_db \
  -e HF_TOKEN=your_token \
  lumina_api:prod
```

### Via Docker Compose

```bash
# Development (from project root)
./run.sh dev

# Production
./run.sh prod

# Build specific environment
./run.sh build --dev    # Development images only
./run.sh build --prod   # Production images only
```

📚 **More:** See [DOCKER_GUIDE.md](../DOCKER_GUIDE.md) for complete Docker documentation

---

## Architecture

### Clean Architecture (Hexagonal)

```
┌─────────────────────────────────────────┐
│           API Layer (routes.py)         │
├─────────────────────────────────────────┤
│    Services (ingestion, search, analysis)
├─────────────────────────────────────────┤
│  Core Logic / Business Rules            │
├─────────────────────────────────────────┤
│  Interfaces (ILLMProvider)              │
├─────────────────────────────────────────┤
│  Adapters (HF, PostgreSQL, Repository)  │
└─────────────────────────────────────────┘
```

### Key Components

#### 1. **Database Layer** (`infrastructure/database/`)

**Models** (`models.py`):
```python
class BookModel(Base):
    id: int
    title: str
    author: str
    content_summary: str
    embedding: Vector(384)  # pgvector
    created_at: datetime
```

**Repository** (`repository.py`):
```python
class BookRepository:
    def add_book(...)      # Add new book
    def semantic_search(...) # Find similar books
    def get_book_by_id(...) # Fetch by ID
```

#### 2. **Intelligence Layer** (`infrastructure/llm/`)

**Interface** (`interface.py`):
```python
class ILLMProvider(ABC):
    async def generate_embedding(text: str) -> List[float]
    async def analyze_sentiment(text: str) -> Dict[str, Any]
```

**Implementation** (`hf_adapter.py`):
```python
class HuggingFaceProvider(ILLMProvider):
    # Uses sentence-transformers for embeddings
    # Uses Llama 3 for sentiment analysis
```

#### 3. **Service Layer** (`services/`)

- **IngestionService**: Process books → generate embeddings → store
- **SearchService**: Query → vectorize → similarity search
- **AnalysisService**: Text → emotional arc analysis

#### 4. **API Layer** (`api/routes.py`)

- `POST /api/v1/books/ingest` - Add book
- `POST /api/v1/search` - Search semantically
- `POST /api/v1/analyze` - Analyze sentiment
- `GET /api/v1/health` - Health check

---

## Dependencies

### Core
- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **pydantic** - Data validation
- **sqlalchemy** - ORM

### Database
- **psycopg2** - PostgreSQL driver
- **pgvector** - Vector support

### AI/ML
- **torch** - PyTorch backend
- **transformers** - HuggingFace models
- **sentence-transformers** - Embedding models

See `requirements.txt` for full list.

---

## API Endpoints

### Health Check
```
GET /api/v1/health
```

### Ingest Book
```
POST /api/v1/books/ingest
{
  "title": "Book Title",
  "author": "Author Name",
  "content": "Book content..."
}
```

### Semantic Search
```
POST /api/v1/search
{
  "query": "cosmic exploration",
  "limit": 5
}
```

### Emotional Analysis
```
POST /api/v1/analyze
{
  "content": "Text to analyze...",
  "segments": 10
}
```

Full documentation: [docs/API_REFERENCE.md](../docs/API_REFERENCE.md)

---

## Development

### Adding New Endpoint

1. Create service in `services/`
2. Add route in `api/routes.py`
3. Define request/response models with Pydantic
4. Add tests in `tests/`

Example:
```python
# api/routes.py
from pydantic import BaseModel

class MyRequest(BaseModel):
    field: str

@router.post("/my-endpoint")
async def my_endpoint(request: MyRequest):
    """Description"""
    return {"status": "success"}
```

### Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/

# With coverage
pytest --cov=src tests/
```

### Code Style

Follow PEP 8 and use type hints:

```python
# Good
async def search(query: str, limit: int = 5) -> List[Book]:
    """Search for books."""
    pass

# Bad
async def search(query, limit=5):
    pass
```

---

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/lumina_db

# HuggingFace
HF_TOKEN=hf_your_token_here
LLM_MODEL_NAME=meta-llama/Meta-Llama-3-8B-Instruct

# Optional
LOG_LEVEL=INFO
WORKERS=4
```

---

## Running Database Seeds

```bash
# Via Docker
docker exec lumina_api python seed_data.py

# Via run.sh
./run.sh seed

# Locally
python seed_data.py
```

This inserts 3 sample books with embeddings.

---

## Troubleshooting

**"Out of Memory" error:**
- Reduce model size in `.env`: `LLM_MODEL_NAME=distilbert-base-uncased`
- Increase Docker memory to 16GB

**"Connection refused" to database:**
- Ensure PostgreSQL is running
- Check DATABASE_URL is correct
- Wait 30 seconds for DB to initialize

**"Module not found" errors:**
- Install dependencies: `pip install -r requirements.txt`
- Ensure virtual environment is activated

See [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md) for more issues.

---

## Performance Optimization

### Database
```sql
-- Add vector index for faster search
CREATE INDEX ON books USING ivfflat (embedding vector_cosine_ops);
```

### Caching
```python
# Future: Add Redis caching for frequently accessed embeddings
```

### Scaling
```yaml
# Run multiple workers
WORKERS=4  # In environment
```

---

## Security

- ✅ Input validation via Pydantic
- ✅ SQL injection prevention (ORM)
- ✅ Type safety with Python type hints
- ✅ CORS configured in main.py
- ⏳ OAuth2/JWT (Phase 2)

---

## Monitoring

### Logs
```bash
# View logs
docker compose logs -f api

# With timestamps
docker compose logs -f --timestamps api
```

### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

### Metrics (Future)
- Response times
- Error rates
- Database query performance

---

## Related Documentation

- [API_REFERENCE.md](../docs/API_REFERENCE.md) - Full API documentation
- [ARCHITECTURE.md](../ARCHITECTURE.md) - System design
- [CONTRACTS.md](./docs/CONTRACTS.md) - Interface contracts
- [DATABASE.md](../database.md) - Database details
- [CONTRIBUTING.md](../docs/CONTRIBUTING.md) - Development guide

---

## Contributing

See [CONTRIBUTING.md](../docs/CONTRIBUTING.md) for:
- Code standards
- Commit message format
- Pull request process
- Testing requirements

---

**Last Updated:** February 11, 2026  
**Version:** 1.0  
**Python:** 3.11+
