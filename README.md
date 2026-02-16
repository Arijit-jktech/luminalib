# 🌌 LuminaLib: AI-Powered Semantic Library

LuminaLib is a modern, full-stack library management system that moves beyond keyword searching. By leveraging **Vector Embeddings** and **Llama 3**, it allows users to discover books based on abstract concepts, themes, and emotional resonance.

---

## 🚀 Key Features (MVP)

* **Semantic Search:** Search using natural language (e.g., "stories about existential dread").
* **Intelligence Engine:** Uses **Hugging Face Transformers** for high-dimensional vectorization.
* **Emotional Arc Dashboard:** Analyzes sentiment trajectory using **Llama 3**.
* **Vector Persistence:** High-performance similarity matching via **PostgreSQL + pgvector**.
* **Modern UI:** Responsive interface built with **Next.js** and **Tailwind CSS**.

---

## 🛠️ Tech Stack

### **Backend**

* **Core:** Python 3.11 / FastAPI
* **AI/ML:** Hugging Face (`transformers`, `sentence-transformers`)
* **Database:** PostgreSQL + `pgvector` extension
* **Logic:** Clean Architecture / Repository Pattern

### **Frontend**

* **Framework:** Next.js 14+ (App Router)
* **Visuals:** Chart.js (Sentiment Analysis visualization)

### **DevOps**

* **Orchestration:** Unified Docker Compose (Dev/Prod variants)
* **Automation:** `run.sh` Management Wrapper

---

## 📂 Project Structure

```text
luminalib/
├── backend/            # Python FastAPI Service (Lumina-Core)
├── frontend/           # Next.js Application (Lumina-Web)
├── docker-compose.yml  # Base Infrastructure Logic
├── docker-compose.prod.yml # Production Overrides
├── .env                # Single Source of Truth (Secrets)
└── run.sh              # Project Orchestrator

```

---

## ⚡ Quick Start

### 1. Prerequisites

* Docker & Docker Compose installed.
* A Hugging Face Access Token (with permissions for Llama 3).

### 2. Configuration

Create a `.env` file in the root directory:

```text
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_NAME=lumina_db
HF_TOKEN=your_huggingface_token_here
API_URL=http://localhost:8000
```

### 3. Launch & Seed

The project uses a custom orchestrator to handle environment merging and data seeding.

**For Development (Hot-reload enabled):**

```bash
chmod +x run.sh
./run.sh dev
```

**For Production (Hardened/Background):**

```bash
./run.sh prod
```

**Seed the Library:**
To populate the system with initial AI-indexed books, run:

```bash
./run.sh seed
```

---

## 📚 Documentation

Complete documentation is available in the `docs/` directory:

| Guide | Purpose |
|-------|---------|
| [📖 docs/INDEX.md](./docs/INDEX.md) | **Start here** - Documentation roadmap |
| [⚡ docs/QUICKSTART.md](./docs/QUICKSTART.md) | 5-minute setup guide |
| [🏗️ docs/ARCHITECTURE.md](./docs/ARCHITECTURE_PROPOSAL.md) | System design and philosophy |
| [💾 docs/DATABASE.md](./DATABASE.md) | Database configuration and operations |
| [🔌 docs/API_REFERENCE.md](./docs/API_REFERENCE.md) | Complete API endpoints |
| [🚢 docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) | Production deployment |
| [🐛 docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md) | Common issues & solutions |
| [🤝 docs/CONTRIBUTING.md](./docs/CONTRIBUTING.md) | Development guide |
| [📋 HANDOVER.md](./HANDOVER.md) | Operations checklist |

---
 
## 🗺️ Roadmap (Phase 2)

* [ ] **Recommendation Engine:** Suggest books using vector proximity.
* [ ] **Automated PDF Ingestion:** Upload via OCR and LangChain chunking.
* [ ] **Redis Caching:** Optimize high-compute sentiment results.
* [ ] **User Auth:** Personalized libraries and history.

---

## 📄 License

MIT License - Created as a showcase of Operational AI Maturity.

---
