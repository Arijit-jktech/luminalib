# Docker Networking Guide — LuminaLib

## Problem: API_URL in Containerized Environments

When running LuminaLib with Docker Compose, the frontend (`web` container) and backend (`api` container) run in separate isolated environments. The original hardcoded `localhost:8000` doesn't work because:

- **Inside the `web` container:** `localhost` refers to the web container's internal loopback, not the API service.
- **Result:** The frontend fails to reach the API with connection refused or timeout errors.

## Solution: Docker Bridge Network & Service Hostnames

Docker Compose automatically creates a bridge network (`lumina-net`) that connects all services. Within this network, **each service is reachable by its container name as a hostname**.

### Key Configuration

**`docker-compose.yml`** now sets:

```yaml
web:
  environment:
    # Inside Docker, use the service container name (lumina_api) not localhost
    - NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL:-http://lumina_api:8000}
```

**`.env.example`** now documents the three URL strategies:

| Environment | URL | Rationale |
|---|---|---|
| **Docker Compose** | `http://lumina_api:8000` | Internal service-to-service communication via bridge network |
| **Local Dev (no Docker)** | `http://localhost:8000` | Browser and backend on same host |
| **Production** | `https://api.yourdomain.com` | External clients via public domain |

---

## Running LuminaLib

### Option 1: Docker Compose (Recommended)

**Setup:**
```bash
cp .env.example .env
# Edit .env if needed (defaults are sensible for dev)
docker compose up --build
```

**What happens:**
1. Docker Compose creates bridge network `lumina-net`
2. Services (`db`, `api`, `web`) connect to the network
3. Web container receives `NEXT_PUBLIC_API_URL=http://lumina_api:8000`
4. Frontend in web container can reach `http://lumina_api:8000` (resolves inside the network)
5. Externally, access the app at `http://localhost:3000`

**URL flow:**
```
Browser (host) → http://localhost:3000
  ↓ (port map)
  web container (http://lumina_api:8000 via lumina-net)
  ↓ (bridge network DNS)
  api container (http://lumina_api:8000)
```

---

### Option 2: Local Development (No Docker)

If you're running the backend and frontend locally without Docker:

```bash
# Terminal 1: Start the backend
cd backend
export DATABASE_URL="postgresql://postgres:local_dev_pass@localhost:5432/lumina_db"
uvicorn src.main:app --reload

# Terminal 2: Start the frontend
cd frontend
export NEXT_PUBLIC_API_URL="http://localhost:8000"
npm run dev
```

**Browser:**
- Frontend: `http://localhost:3000`
- API: `http://localhost:8000`

---

### Option 3: Production Deployment

For production, override `NEXT_PUBLIC_API_URL` with your domain:

```bash
# Using environment variables or secrets vault
export NEXT_PUBLIC_API_URL="https://api.yourdomain.com"

# Or in a production docker-compose.prod.yml:
web:
  environment:
    - NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## DNS & Service Discovery in Docker

### How It Works

When `web` container tries to connect to `http://lumina_api:8000`:

1. Docker's embedded DNS resolver intercepts the request to `lumina_api`
2. DNS server looks up `lumina_api` in the bridge network
3. Returns the IP address of the `api` container
4. Connection succeeds

### Key Files

- **docker-compose.yml:** Defines services, network (`lumina-net`), and default URL env var
- **frontend/src/lib/api/client.ts:** Uses `NEXT_PUBLIC_API_URL` env var with fallback to `localhost:8000`
- **.env.example:** Documents the three URL strategies

---

## Troubleshooting

### "Connection refused" or Timeout

**Symptom:** Frontend loads but can't reach the API.

**Check:**
```bash
# Inside the web container
docker exec lumina_web curl http://lumina_api:8000/api/v1/health

# Should return 200 if API is healthy
```

**Fix:**
- Ensure `NEXT_PUBLIC_API_URL` is set correctly in docker-compose.yml (should be `http://lumina_api:8000`)
- Check API container is running and healthy: `docker ps`
- Verify network: `docker network inspect lumina-net` (should show all three services)

### API works locally but fails in Docker

**Symptom:** Running backend locally and Docker frontend works, but container-to-container fails.

**Fix:**
- Set `NEXT_PUBLIC_API_URL=http://host.docker.internal:8000` to reach the host from Docker (Mac/Windows)
- Or: Ensure both backend and frontend are in the same Docker Compose stack

---

## Development Tips

### Hot-reload in Docker

Both `web` and `api` services have code volume mounts for hot-reload:

```yaml
web:
  volumes:
    - ./frontend:/app  # Code changes reload automatically
api:
  volumes:
    - ./backend:/app   # Code changes reload automatically
```

### Debugging URLs

To see which URL the frontend is using:

```bash
# Check the built Next.js config
docker exec lumina_web env | grep NEXT_PUBLIC_API_URL

# Or inspect the API client log in browser console
# (the APIClient class logs URL attempts)
```

### Custom Networks

To connect external services or use a different network name:

```yaml
# docker-compose.yml
networks:
  custom-net:
    driver: bridge
    
services:
  api:
    networks:
      - custom-net
```

---

## Summary

| Element | Role |
|---------|------|
| **`lumina-net` bridge** | Isolates services; enables DNS-based service discovery |
| **`lumina_api` hostname** | How `web` container reaches the API service within the network |
| **Port mapping (`8000:8000`)** | Exposes API to the host; not used for container-to-container comms |
| **`NEXT_PUBLIC_API_URL` env var** | Centralized configuration for the frontend's API endpoint |

The fix ensures that **inside Docker, services communicate via internal hostnames, while external clients (browsers) connect via localhost or public domain** — a standard Docker Compose pattern in 2026.
