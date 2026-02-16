# 🐛 Troubleshooting Guide

Solutions for common issues in LuminaLib.

## Table of Contents

- [AI & Memory Issues](#ai--memory-issues)
- [Database Issues](#database-issues)
- [API Issues](#api-issues)
- [Frontend Issues](#frontend-issues)
- [Docker Issues](#docker-issues)
- [Environment Issues](#environment-issues)

- [Logging & Request Tracing](#logging--request-tracing)

---

## Logging & Request Tracing

The backend includes a centralized logging configuration and a lightweight request-tracing middleware to improve observability and debugging.

- **Where to look:** `backend/src/app/core/logging_config.py` and `backend/src/app/core/middleware.py`.
- **Log format:** Console-friendly formatter with a request id: `%(asctime)s %(levelname)s %(name)s [%(request_id)s] %(message)s`.
- **Request tracing:** Middleware injects an `X-Request-ID` response header (accepts `X-Request-ID` from clients) and stores the id in a ContextVar so it is included in all log records.
- **Logged events:** `request.start`, `request.finish` (includes `elapsed_ms`), unhandled exceptions (with stack trace), and key repository/database events.

Quick examples:

```bash
# Run API locally
cd backend
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

```bash
# Send a request with an explicit id
curl -v -H "X-Request-ID: my-test-id-123" http://localhost:8000/api/v1/health
# The response will include X-Request-ID and logs will contain [my-test-id-123]
```

Customizing logging:

- Edit `DEFAULT_LOGGING` in `backend/src/app/core/logging_config.py` to change handlers/formatters.
- For JSON logs (recommended for production containers), install `python-json-logger` and replace the console formatter with `pythonjsonlogger.jsonlogger.JsonFormatter` in the logging config.

Best practices:

- Keep log levels conservative in production (INFO or WARN) and enable DEBUG only for short-lived troubleshooting.
- Emit meaningful structured messages (use `extra={...}` for additional context if needed).
- Route logs to stdout/stderr so container logging drivers (or Kubernetes) can collect them.


## AI & Memory Issues

### Container Crashes (Exit Code 137)

**Problem:** API container exits immediately after starting
```
Exit Code 137 = Out of Memory (OOM)
```

**Solution:**
1. Increase Docker memory allocation
2. Go to **Docker Desktop** → Settings → Resources
3. Set Memory to **16GB or more**
4. Restart Docker
5. Rebuild: `./run.sh stop && ./run.sh dev`

**Alternative:** Use smaller model
```env
# In .env, use DistilBERT instead
LLM_MODEL_NAME=distilbert-base-uncased
```

---

### Infinite Loading on Startup

**Problem:** Backend logs show download progress for hours

**Cause:** First startup downloads 5GB+ of model weights

**Solution:**
1. This is normal behavior
2. Check logs: `docker compose logs -f api`
3. Wait for "Model loaded successfully" message
4. Be patient! (5-30 minutes depending on internet)

**To Monitor:**
```bash
docker exec lumina_api ls -lh /root/.cache/huggingface/hub/
```

---

### "CUDA Out of Memory" Error

**Problem:** Backend logs show CUDA memory error

**Solution:** GPU is out of memory
```bash
# Force CPU-only mode
# In docker-compose.yml, change:
# - torch --index-url https://download.pytorch.org/whl/cpu
```

---

### HuggingFace 401/403 Unauthorized

**Problem:** Backend logs show HF authentication error

**Cause:** Invalid or missing HF token

**Solution:**
1. Generate new token at [huggingface.co](https://huggingface.co/settings/tokens)
2. Update `.env`:
   ```env
   HF_TOKEN=hf_your_new_token_here
   ```
3. Accept model license at [Llama-3-8B](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct)
4. Restart: `./run.sh stop && ./run.sh dev`

---

## Database Issues

### "Table 'books' does not exist"

**Problem:** API logs show table not found error

**Solution:** Initialize database with seed data
```bash
./run.sh seed
```

Or manually initialize:
```bash
docker exec lumina_api python -m src.app.infrastructure.database.db_config
```

---

### "Connection Refused" (API → DB)

**Problem:** 
```
Error: Connection refused to localhost:5432
```

**Cause:** Database container not ready

**Solutions:**

Option 1: Wait for DB to be ready
```bash
docker compose logs db  # Check if DB is healthy
sleep 30
./run.sh dev
```

Option 2: Restart stack
```bash
./run.sh stop
./run.sh dev
```

Option 3: Clean restart
```bash
docker compose down -v  # Remove volumes
./run.sh dev
./run.sh seed  # Re-seed data
```

---

### "Extension 'vector' does not exist"

**Problem:** Database error about missing pgvector

**Cause:** Using wrong PostgreSQL image

**Solution:** Ensure docker-compose uses correct image
```yaml
# docker-compose.yml
db:
  image: pgvector/pgvector:pg16  # MUST be pgvector, not postgres
```

---

### Cannot Connect to Database CLI

**Problem:** 
```
docker exec -it lumina_db psql: command not found
```

**Solution:** Use full psql path
```bash
docker exec -it lumina_db psql -U postgres -d lumina_db
```

---

## API Issues

### "Cannot GET /api/v1/search"

**Problem:** 404 error on search endpoint

**Solution:** POST not GET
```bash
# Wrong: GET request
curl http://localhost:8000/api/v1/search?query=test

# Correct: POST request
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'
```

---

### API Returns Empty Results

**Problem:** Search returns no books

**Solution:** 
1. Check database has data: `./run.sh status`
2. Seed database: `./run.sh seed`
3. Verify books exist:
   ```bash
   docker exec -it lumina_db psql -U postgres -d lumina_db
   \c lumina_db
   SELECT COUNT(*) FROM books;
   ```

---

### "Models not yet initialized" (503)

**Problem:** API returns Service Unavailable

**Solution:** Wait for models to load
```bash
# Check logs
docker compose logs api

# Wait for message: "Model loaded successfully"
```

---

## Frontend Issues

### "Failed to fetch from API"

**Problem:** Frontend search doesn't work, console shows fetch error

**Solution:**
1. Check API is running: `curl http://localhost:8000/api/v1/health`
2. Check frontend env var in docker-compose:
   ```yaml
   environment:
     - NEXT_PUBLIC_API_URL=http://localhost:8000
   ```
3. Restart frontend:
   ```bash
   docker compose restart web
   ```

---

### "Cannot find module '@/components/SearchBar'"

**Problem:** Frontend build fails with import error

**Solution:** Clear Next.js cache
```bash
docker exec lumina_web rm -rf .next
docker compose restart web
```

---

### Styling looks broken (no Tailwind CSS)

**Problem:** Page loads but styling is missing

**Solution:**
1. Check Tailwind build:
   ```bash
   docker compose logs web
   ```
2. Rebuild frontend:
   ```bash
   docker compose down
   docker compose up --build web
   ```

---

## Docker Issues

### "Port 3000 is already in use"

**Problem:**
```
Error: Port 3000 is already allocated
```

**Solution:**

Find and kill process:
```bash
# macOS/Linux
lsof -i :3000
kill -9 <PID>

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

Or use different port:
```yaml
# docker-compose.yml
web:
  ports:
    - "3001:3000"  # Changed from 3000 to 3001
```

---

### "Port 5432 is already in use"

**Problem:** Database port conflict

**Solution:**
```bash
# Check what's using port 5432
lsof -i :5432

# Option 1: Kill the process
kill -9 <PID>

# Option 2: Use different port in docker-compose.yml
ports:
  - "5433:5432"  # Changed from 5432 to 5433
```

---

### "Cannot find image 'pgvector/pgvector:pg16'"

**Problem:** Docker fails to pull image

**Solution:**
1. Check internet connection
2. Retry build:
   ```bash
   docker compose pull
   ./run.sh dev
   ```

---

### Docker daemon not running

**Problem:**
```
Cannot connect to Docker daemon
```

**Solution:**
- **macOS:** Click Docker icon in menu bar
- **Linux:** `sudo systemctl start docker`
- **Windows:** Start Docker Desktop app

---

## Environment Issues

### ".env file not found"

**Problem:** Backend fails to load environment variables

**Solution:** Create .env file
```bash
cp .env.example .env
# Edit .env with your values
```

---

### Wrong Environment Variables

**Problem:** API fails to connect to database

**Solution:** Verify .env file
```bash
# Check .env
cat .env

# Should contain:
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=lumina_db
HF_TOKEN=hf_your_token
API_URL=http://localhost:8000
```

---

## Getting Help

### Collect Debug Information

When reporting issues, provide:
```bash
# System info
docker --version
docker compose --version

# Logs
docker compose logs api > api_logs.txt
docker compose logs db > db_logs.txt
docker compose logs web > web_logs.txt

# Status
docker compose ps
./run.sh status

# Environment
cat .env
```

### Check Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f api
docker compose logs -f db
docker compose logs -f web

# Last 50 lines
docker compose logs --tail 50 api
```

---

## Performance Issues

### Search is Slow

**Problem:** Queries take >5 seconds

**Solution:**
1. Check database load:
   ```bash
   docker exec -it lumina_db psql -U postgres -d lumina_db
   \d+ books  # Check if indices exist
   ```
2. Add vector index:
   ```sql
   CREATE INDEX ON books USING ivfflat (embedding vector_cosine_ops);
   ```

### High CPU Usage

**Problem:** API uses 100% CPU

**Solution:**
1. Check running queries:
   ```bash
   docker stats lumina_api
   ```
2. Reduce number of workers in uvicorn command
3. Upgrade hardware if persistent

---

## Still Stuck?

1. Check [INDEX.md](./INDEX.md) for documentation map
2. Review [API_REFERENCE.md](./API_REFERENCE.md) for endpoint details
3. Check [DATABASE.md](../database.md) for database details
4. Open an issue with:
   - Error message
   - Logs (from `docker compose logs`)
   - Your environment (OS, Docker version, .env setup)

---

**Last Updated:** February 16, 2026
