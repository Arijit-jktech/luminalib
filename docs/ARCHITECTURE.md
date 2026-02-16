# LuminaLib — Architecture & Design Rationale

---

## Philosophy

LuminaLib is an intelligent digital library that uses local AI (**Llama 3**) to understand book content.  
It replaces standard keyword matching with **contextual awareness**.

Goals for this submission:
- Deliver a container‑first, maintainable full‑stack application.
- Clear separation of concerns and layered design across frontend/backends.
- Replaceable infrastructure pieces (LLM provider, storage) via small adapter interfaces.
- Ensure a smooth developer experience: `docker compose up --build` should bring the stack up.
- Operational maturity: healthchecks, fast-fail on missing secrets, and minimal startup-time blockers.

---

## Minimal Feature Roadmap

- **AI Ingestion**  
   Automatic text chunking and vector embedding generation upon upload.

- **Semantic Search**  
   Concept-based discovery (e.g., *"Finding peace after loss").*

- **Emotional Arc**  
   Sentiment analysis visualization per book.

- **Contextual Recommendations**  
   Similarity-based suggestions using vector math.

---

## High-level Architecture

- **Frontend:** Next.js (App Router) with a service layer and `APIClient` for all network interactions.
- **Backend:** FastAPI with a service layer, infrastructure adapters (`ILLMProvider`, repositories), and startup lifecycle hooks for model loading and DB initialization.
- **DB:** Postgres + `pgvector` for semantic vector search.
- **LLM:** Hugging Face adapter for local model runtime. A `ILLMProvider` interface allows swapping to a `MockLLMProvider` or cloud provider.
- **Orchestration:** `docker-compose.yml` coordinates `web`, `api`, and `db` and provides a developer-first entry point.

---

## AI & RAG (Retrieval-Augmented Generation) Architecture

### Core RAG Pipeline

LuminaLib implements a **Retrieval-Augmented Generation** pipeline that combines semantic search with language models for intelligent book discovery and analysis:

```
┌─────────────────────────────────────────────────────────────────┐
│                    RAG Pipeline Overview                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  [Book Data]                  [User Query]                        │
│      │                              │                            │
│      ▼                              ▼                            │
│  ┌─────────────────┐      ┌──────────────────┐                  │
│  │ Ingestion Layer │      │  Query Encoder   │                  │
│  │  - Parse Books  │      │  (HuggingFace)   │                  │
│  │  - Extract Text │      │  - Tokenize      │                  │
│  └────────┬────────┘      │  - Generate Vec  │                  │
│           │               └────────┬─────────┘                  │
│           ▼                        │                            │
│  ┌─────────────────┐              │                            │
│  │ Embedding Layer │◄─────────────┘                            │
│  │ - HF Embedding  │                                           │
│  │ - Normalize     │                                           │
│  └────────┬────────┘                                           │
│           │                                                     │
│           ▼                                                     │
│  ┌──────────────────────┐       ┌──────────────────┐           │
│  │ pgvector DB          │       │ Semantic Search  │           │
│  │ - Store embeddings   │──────►│ (Vector cosine   │           │
│  │ - Index vectors      │       │  similarity)     │           │
│  └──────────────────────┘       └────────┬─────────┘           │
│                                          │                     │
│                                          ▼                     │
│                                  ┌──────────────┐              │
│                                  │  Top-K Books │              │
│                                  │  (Retrieved) │              │
│                                  └────────┬─────┘              │
│                                           │                    │
│                        ┌──────────────────┼──────────────────┐ │
│                        ▼                  ▼                  ▼ │
│              ┌──────────────────┐ ┌──────────┐  ┌─────────────┐│
│              │ Sentiment  Analysis│ │   LLM   │  │  Results   ││
│              │ (HuggingFace)     │ │Aggregat.│  │  Synthesis ││
│              └────────┬──────────┘ └────┬─────┘  └─────────────┘│
│                       │                 │                       │
│                       └────────┬────────┘                        │
│                                ▼                                │
│                        ┌───────────────┐                       │
│                        │  Final Result │                       │
│                        │  (Books +     │                       │
│                        │   Sentiment)  │                       │
│                        └───────────────┘                       │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Component Breakdown

**1. Ingestion Service** (`backend/src/services/ingestion_service.py`)
- Parses book metadata and content from data sources
- Extracts text chunks for semantic understanding
- Invokes the LLM provider to generate embeddings for each book
- Stores raw book data and embeddings in PostgreSQL + pgvector

**2. Embedding Layer** (`backend/src/infrastructure/llm/`)
- `ILLMProvider` interface: Abstract contract for embedding and sentiment operations
- `HuggingFaceProvider`: Uses pre-trained transformer models for:
  - **Embedding**: Convert text to high-dimensional vectors (e.g., 768-dim via `sentence-transformers`)
  - **Sentiment**: Classify emotional tone of text
- `MockLLMProvider`: Placeholder for testing and lightweight deployments

**3. Storage Layer** (`backend/src/infrastructure/database/`)
- PostgreSQL with pgvector extension
- Stores:
  - Book records (metadata, title, summary)
  - Embedding vectors (normalized, indexed for fast retrieval)
  - Sentiment scores and metadata
- Vectors are indexed using pgvector's HNSW approximation for sub-millisecond queries

**4. Search Service** (`backend/src/services/search_service.py`)
- Semantic similarity search: Given a query vector, find nearest neighbors
- Hybrid filtering: Combine vector similarity with metadata filters
- Returns top-K relevant books ranked by cosine similarity

**5. Analysis Service** (`backend/src/services/analysis_service.py`)
- Aggregates sentiment scores across retrieved books
- Generates insights (e.g., "Overall sentiment: positive")
- Could integrate LLM summarization for advanced use cases

### Key Design Decisions

- **Separation of Concerns:** LLM logic is isolated in the adapter layer, making it testable and swappable.
- **Efficient Retrieval:** pgvector's HNSW indexing allows semantic search on millions of vectors in real time.
- **Stateless Processing:** Embeddings are pre-computed during ingestion; queries are independently processed without session state.
- **Extensibility:** New LLM providers (OpenAI, Cohere, local Ollama) can be added by implementing `ILLMProvider`.

---

## End-to-End Request Flows

### Flow 1: Book Ingestion (Admin / One-time)

```
1. Admin uploads book data (CSV, JSON, or API)
   │
   ├─► Backend receives POST /api/ingest
   │   │
   │   ├─► IngestionService.ingest_books()
   │   │   │
   │   │   ├─► Parse book metadata (title, author, summary)
   │   │   │
   │   │   ├─► For each book:
   │   │   │   ├─► Call ILLMProvider.embed(text)
   │   │   │   │   └─► HuggingFaceProvider generates 768-dim vector
   │   │   │   │
   │   │   │   └─► Store book + vector in PostgreSQL + pgvector
   │   │   │
   │   │   └─► Return success with count
   │   │
   │   └─► Return 200 { "ingested": 150 }
   │
   └─► Frontend displays confirmation
```

**Key Points:**
- Embeddings are computed once and cached in pgvector
- This is a batch operation, typically run offline
- Takes ~1-5ms per book depending on model size

---

### Flow 2: Search Query (User-facing, Real-time)

```
1. User enters search query: "fantasy books with magic"
   │
   ├─► Frontend.SearchBar captures input
   │   │
   │   └─► Calls BookService.searchBooks(query)
   │       │
   │       └─► Makes GET /api/search?q=fantasy%20books%20with%20magic
   │
   ├─► Backend receives GET /api/search
   │   │
   │   ├─► Extract query: "fantasy books with magic"
   │   │
   │   ├─► SearchService.semantic_search(query)
   │   │   │
   │   │   ├─► Call ILLMProvider.embed(query)
   │   │   │   └─► HuggingFaceProvider returns query vector
   │   │   │
   │   │   ├─► Execute pgvector similarity query:
   │   │   │   ```sql
   │   │   │   SELECT id, title, summary, similarity(vector, query_vec)
   │   │   │   FROM books
   │   │   │   ORDER BY vector <=> query_vec
   │   │   │   LIMIT 10
   │   │   │   ```
   │   │   │
   │   │   └─► Return top 10 books with similarity scores
   │   │
   │   ├─► AnalysisService.analyze_results(books)
   │   │   │
   │   │   ├─► For each book, compute/retrieve sentiment
   │   │   │   └─► Call ILLMProvider.analyze_sentiment(summary)
    │   │   │
    │   │   └─► Return aggregated metrics
   │   │
   │   └─► Return 200 {
   │       "results": [
   │         {
   │           "id": 1,
   │           "title": "The Lord of the Rings",
   │           "similarity": 0.87,
   │           "sentiment": "positive"
   │         },
   │         ...
   │       ],
   │       "totalCount": 10
   │     }
   │
   ├─► Frontend receives results
   │   │
   │   ├─► Extract results array
   │   │
   │   ├─► Render BookCard components for each result
   │   │
   │   └─► Display SentimentChart aggregating sentiment distribution
   │
   └─► User sees relevant books ranked by relevance
```

**Latency Breakdown:**
- Query encoding: ~2-5ms (HuggingFace model inference)
- Vector search: ~1-10ms (pgvector HNSW, depends on DB size)
- Sentiment analysis: ~3-5ms per book (batch inference)
- **Total end-to-end: ~50-200ms** for 10 results

---

### Flow 3: Book Details with Analysis (Optional Advanced)

```
1. User clicks on a specific book result
   │
   ├─► Frontend calls GET /api/books/{id}
   │
   ├─► Backend BookRepository.get_book_by_id(id)
   │   │
   │   └─► Query PostgreSQL for full book record + vector
   │
   ├─► AnalysisService.deep_analysis(book)
   │   │
   │   ├─► Retrieve detailed sentiment breakdown
   │   │
   │   ├─► Optional: Generate LLM summary if enabled
   │   │   └─► Call ILLMProvider.summarize(book_text)
   │   │
   │   └─► Return enriched data
   │
   └─► Frontend displays SentimentChart with detailed breakdown
```

---

## Request Flow Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                      FRONTEND (Next.js)                         │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐   │
│  │  SearchBar   │────►│ BookService  │────►│  APIClient   │   │
│  └──────────────┘     └──────────────┘     └──────┬───────┘   │
└─────────────────────────────────────────────────────┼───────────┘
                                                      │ HTTP
                                                      ▼
┌────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  /api/search, /api/ingest, /api/books/{id}              │  │
│  └────────────────┬─────────────────────────────────────────┘  │
│                   │                                             │
│  ┌────────────────┴──────────────────────┐                     │
│  │        Service Layer                  │                     │
│  │  ├─ SearchService                     │                     │
│  │  ├─ IngestionService                  │                     │
│  │  └─ AnalysisService                   │                     │
│  └────────┬─────────────────────────┬────┘                     │
│           │                         │                          │
│  ┌────────▼──────┐        ┌────────▼──────┐                   │
│  │  ILLMProvider │        │  BookRepository│                   │
│  ├─ HF Adapter   │        │  (SQLAlchemy)  │                   │
│  ├─ Mock Adapter │        └────────┬───────┘                   │
│  └────────┬──────┘                 │                          │
│           │                        │                          │
│  ┌────────┴────────────────────────┴────┐                     │
│  │     Infrastructure Layer              │                     │
│  │  ┌──────────────────────────────┐   │                     │
│  │  │  PostgreSQL + pgvector       │   │                     │
│  │  │  ├─ books (id, title, ...)   │   │                     │
│  │  │  ├─ embeddings (vector)      │   │                     │
│  │  │  └─ HNSW index for search    │   │                     │
│  │  └──────────────────────────────┘   │                     │
│  └──────────────────────────────────────┘                     │
└────────────────────────────────────────────────────────────────┘
```

---

## Frontend — Key Decisions

- **Layering:** UI components are presentation-first; network logic lives in `APIClient` and higher-level `BookService`. This prevents scattered fetch logic and simplifies testing.
- **SSR Considerations:** Interactive components are client-side; move initial data or health checks into server components for SSR where useful.
- **Types:** Domain shapes are typed with TypeScript to improve maintainability.

Opportunities:
- Consolidate all API calls through a single `APIClient` and have `BookService` delegate to it to ensure consistent payloads.

---

## Backend — Key Decisions

- **Dependency Injection:** Services accept interfaces (`ILLMProvider`, `BookRepository`) rather than concrete classes, enabling easy replacement of LLM or storage implementations.
- **Adapter Pattern:** `ILLMProvider` is the abstraction for embeddings and sentiment. `HuggingFaceProvider` is one implementation; adding a `MockLLMProvider` is low-friction.
- **Repository Pattern:** `BookRepository` wraps SQLAlchemy and `pgvector` queries so services don’t know SQL details.
- **Startup & Lifespan:** The app initializes DB extensions and (optionally) ML models in FastAPI lifespan hooks. The app now fails fast with a clear message if `DATABASE_URL` is missing.

Opportunities:
- Convert route-level construction of services into FastAPI `Depends` providers, improving testability and clarity.

---

## Docker & Operations

- The provided `docker-compose.yml` is the canonical developer entrypoint. It constructs `DATABASE_URL` for the `api` service from `DB_USER`, `DB_PASSWORD`, and `DB_NAME`.
- Include a `.env.example` in the repo root with required environment variables (no secrets).
- Healthchecks: containers expose health endpoints used by `depends_on` conditions — keep these for deterministic startup ordering.

Run (dev):

```bash
cp .env.example .env

docker compose up --build
```

Run (local backend):

```bash
export DATABASE_URL="postgresql://postgres:local_dev_pass@localhost:5432/lumina_db"
uvicorn src.main:app --reload
```

---

## Security & Secrets

- Use environment variables (or a secret manager in CI/CD) for `HF_TOKEN` and DB credentials.
- Don’t commit `.env` or tokens; provide `.env.example` only.

---

## Trade-offs & Assumptions

- Running large LLMs locally is resource-heavy. The repository includes concrete ML dependencies; for demo/CI, prefer a lightweight `MockLLMProvider`.
- The current submission favors clarity and extensibility over micro-optimizations.

---

**Last Updated:** February 16, 2026
