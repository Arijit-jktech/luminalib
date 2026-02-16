# 🗄️ Database Execution & Storage Architecture

## Summary

- [**How the database runs**](#how-it-runs) – Docker containerization, lifecycle, initialization flow  
- [**Where data exists**](#where-data-exists) – Docker volume locations across different OS  
- [**Data persistence**](#data-persistence) – What happens in different scenarios  
- [**Connection configuration**](#connection-configuration) – Environment variables and connection strings  
- [**Schema details**](#schema--data) – Books table structure with pgvector embeddings  
- [**Initialization steps**](#initialization-process) – Extension setup, table creation, seeding  
- [**Query examples**](#query-the-database-directly) – How to access the database directly  
- [**pgvector operations**](#pgvector-operations) – Semantic search with cosine distance  
- [**Network setup**](#network-configuration) – Service connections within docker-compose  
- [**Backup & recovery**](#backup--recovery) – How to backup and restore data  
- [**Quick commands**](#quick-commands) – Handy CLI commands for database operations  
- [**Summary table**](#summary) – Quick reference of all aspects  

---

## How It Runs

The database is **containerized using Docker** and starts as part of the orchestrated system:

### 1. Container Image
- **Image**: `pgvector/pgvector:pg16`
- PostgreSQL 16 with pgvector extension pre-installed
- Designed specifically for vector embeddings (semantic search)

### 2. Container Lifecycle
- Starts automatically with `./run.sh dev` or `./run.sh prod`
- Runs in isolated Docker container named `lumina_db`
- Accessible on `localhost:5432` (development)
- Behind secure internal network in production

### 3. Initialization Flow
```
Docker starts → PostgreSQL starts → Backend connects
→ init_db() runs → pgvector extension enabled → Tables created
```

---

## Where Data Exists

### During Development

```
Host Machine (/home/gagan/projects/luminalib)
    ↓
    Docker Volume "pg_data" (managed by Docker)
    ↓
    Inside Container: /var/lib/postgresql/data
    ↓
    All database files (tables, indexes, embeddings)
```

### Volume Mount Details

From `docker-compose.yml`:
```yaml
volumes:
  - pg_data:/var/lib/postgresql/data  # Named volume persists data
```

**Location on Host**: 
- **Linux**: `/var/lib/docker/volumes/luminalib_pg_data/_data/`
- **Mac**: Docker Desktop VM manages this
- **Windows**: WSL2 manages this

---

## Data Persistence

| Scenario | Data Persists? | Location |
|----------|---|---|
| Container stops | ✅ Yes | Docker volume `pg_data` |
| Container removed | ✅ Yes | Docker volume still exists |
| `docker compose down` | ✅ Yes | Volume remains |
| `docker compose down -v` | ❌ No | Volume deleted |

---

## Connection Configuration

Your database is configured via **environment variables** (from `.env`):

```env
DB_USER=postgres              # Username
DB_PASSWORD=secret_prod_password  # Password
DB_NAME=lumina_db            # Database name
```

**Backend connection string** (constructed in docker-compose):
```
DATABASE_URL=postgresql://postgres:secret_prod_password@db:5432/lumina_db
```

---

## Schema & Data

### Books Table

Created from `models.py`:

```sql
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255),
    content_summary TEXT,
    embedding vector(384),  -- pgvector column for semantic search
    created_at TIMESTAMP
);
```

### Table Structure

| Column | Type | Purpose |
|--------|------|---------|
| `id` | Integer | Primary Key |
| `title` | String(255) | Book title |
| `author` | String(255) | Book author |
| `content_summary` | Text | Book content/summary |
| `embedding` | Vector(384) | 384-dimensional embedding for semantic search |
| `created_at` | Timestamp | Creation timestamp |

---

## Initialization Process

When backend starts, `db_config.py` runs:

### Step 1: Enable pgvector extension
```python
conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
```

This allows PostgreSQL to store and query vector embeddings.

### Step 2: Create all tables
```python
Base.metadata.create_all(bind=engine)
```

Creates the `books` table from SQLAlchemy models.

### Step 3: Seed data (optional)
```bash
./run.sh seed
```

Populates with 3 sample books with embeddings:
- "The Cosmic Horizon" by A. Star
- "Shadows of the Mind" by E. P. Lore
- "The Green Revolution" by G. Earth

---

## Query the Database Directly

### Access PostgreSQL CLI inside container

```bash
docker exec -it lumina_db psql -U postgres -d lumina_db
```

### View books table
```sql
SELECT id, title, author FROM books;
```

### Check vector embeddings
```sql
SELECT id, title, embedding <-> 'embedding_vector' AS distance 
FROM books 
ORDER BY distance 
LIMIT 5;
```

### Calculate semantic similarity (cosine distance)
```sql
SELECT 
    id, 
    title, 
    embedding <-> '[0.1, 0.2, ..., 0.384]'::vector AS similarity
FROM books
ORDER BY similarity
LIMIT 5;
```

---

## pgvector Operations

### 1. Vector Similarity Search (Cosine Distance)
```python
from sqlalchemy import select
statement = (
    select(BookModel)
    .order_by(BookModel.embedding.cosine_distance(query_vector))
    .limit(5)
)
results = session.execute(statement).scalars().all()
```

### 2. Vector Storage
```python
# Store embedding from HuggingFace
embedding = await hf.generate_embedding("text content")
book = BookModel(
    title="Book Title",
    embedding=embedding  # List[float] of 384 dimensions
)
```

### 3. Index Creation (for performance)
```sql
CREATE INDEX ON books USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

---

## Network Configuration

### Service Connections (docker-compose)

```yaml
networks:
  lumina-net:
    driver: bridge
```

### Connection Details

| Service | Host | Port | Network |
|---------|------|------|---------|
| Database | `db` | `5432` | Internal (lumina-net) |
| API | `api` | `8000` | Internal + exposed |
| Frontend | `web` | `3000` | Internal + exposed |

**From Backend Perspective**:
- Connects to: `postgresql://postgres:secret@db:5432/lumina_db`
- `db` = hostname (Docker internal DNS)
- Only exposed to API service, not to host

---

## Backup & Recovery

### Backup Database
```bash
docker exec lumina_db pg_dump -U postgres lumina_db > backup.sql
```

### Restore Database
```bash
docker exec -i lumina_db psql -U postgres lumina_db < backup.sql
```

### Copy Volume to Host
```bash
docker run --rm -v luminalib_pg_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/db_backup.tar.gz -C /data .
```

---

## Summary

| Aspect | Details |
|--------|---------|
| **Runs as** | Docker container (`pgvector/pgvector:pg16`) |
| **Exists at** | Docker volume `pg_data` (persisted on host) |
| **Connected via** | PostgreSQL protocol on `db:5432` (internal) |
| **Access Method** | Programmatically via Python/SQLAlchemy or CLI via `docker exec` |
| **Data Survival** | Persists through container restarts, only lost if volume deleted |
| **Vector Support** | pgvector extension for 384-dimensional embeddings |
| **Search Type** | Cosine distance similarity matching |

---

## Quick Commands

```bash
# View running database
docker compose ps | grep db

# Connect to database
docker exec -it lumina_db psql -U postgres -d lumina_db

# View database logs
docker compose logs db

# Restart database
docker compose restart db

# Backup data
docker exec lumina_db pg_dump -U postgres lumina_db > backup.sql

# Check volume space
docker volume inspect luminalib_pg_data
```
