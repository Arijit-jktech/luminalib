# LuminaLib Project Handover

## 1. Project Overview

A Semantic Search and Sentiment Analysis platform for libraries. It uses high-dimensional vector embeddings to understand "Concepts" rather than just keywords.

## 2. Technical Architecture

* **Vector DB:** PostgreSQL + `pgvector` (Stores 384-dimension embeddings).
* **LLM Provider:** Hugging Face (DistilBERT for embeddings, Llama 3 for sentiment).
* **API Layer:** FastAPI (Python 3.11).
* **Frontend:** Next.js 14 (App Router) + Tailwind CSS.

## 3. Operational Checklist

### Running the System

1. **Configure:** Populate `.env` with a Hugging Face Token.
2. **Launch:** Run `./run.sh dev` (Local) or `./run.sh prod` (Cloud).
3. **Seed:** Run `./run.sh seed`.

### Critical Endpoints

* **Swagger UI:** `http://localhost:8000/docs`
* **Health:** `http://localhost:8000/api/v1/health`
* **Search:** `POST /api/v1/search`

## 4. Known Constraints & Risks

* **RAM:** Llama 3 requires ~8GB of system RAM to run smoothly in a container.
* **Cold Start:** On first run, the system downloads ~5GB of model weights.

## 5. Maintenance Tasks

* **Backups:** Run `docker exec lumina_db pg_dump -U postgres > backup.sql` weekly.
* **Scaling:** To scale the API, increase the `workers` count in the `uvicorn` command.

---