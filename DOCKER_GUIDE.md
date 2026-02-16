# Docker Build & Deployment Guide

## Quick Start Commands

### Development Environment (with hot-reload)
```bash
./run.sh dev
```
- **Hot-reload enabled** for rapid development
- Code changes reflect immediately
- Slower startup (includes build tools)
- Good for local development

### Production Environment (optimized)
```bash
./run.sh prod
```
- **Optimized images** (significantly smaller)
- **Background mode** (detached)
- **Health checks enabled**
- Fast startup, best for deployment
- Runs with multiple workers

---

## Build-Only Commands

### Build Development Images
```bash
./run.sh build --dev
```
Builds without starting containers. Frontend: ~450MB, Backend: ~800MB

### Build Production Images
```bash
./run.sh build --prod
```
Optimized builds with production settings. Frontend: ~200MB, Backend: ~400MB

---

## How the Multi-Stage Build Works

### Frontend (`frontend/Dockerfile`)
```
Stage 1: dependencies
    ↓ (shared npm install)
Stage 2: development ← Includes build tools, hot-reload
    ↓
Stage 3: builder ← Compiles Next.js
    ↓
Stage 4: production ← Minimal runtime only
    ↓
Final Stage: Selects dev or prod via TARGET arg
```

**Development Mode:**
- Runs `npm run dev` with hot-reload
- Includes all build tools (~450MB)
- Code volume mounted for live updates

**Production Mode:**
- Runs `npm start` with built Next.js
- Only runtime dependencies (~200MB)
- No code volume (code inside image)

### Backend (`backend/Dockerfile`)
```
Stage 1: base
    ↓ (system dependencies)
Stage 2: development ← Single worker, reload mode
    ↓
Stage 3: production ← 4 workers, optimized
    ↓
Final Stage: Selects dev or prod via TARGET arg
```

**Development Mode:**
- Runs `uvicorn` with `--reload`
- Single worker process
- Includes development dependencies

**Production Mode:**
- Runs `uvicorn` with 4 workers
- Production-ready settings
- Non-root user (security)
- Slim dependencies only

---

## Manual Build with Docker CLI

### Build Frontend Development Image
```bash
cd frontend
docker build --target development -t luminalib-web:dev .
docker run -p 3000:3000 luminalib-web:dev
```

### Build Frontend Production Image
```bash
cd frontend
docker build --target production -t luminalib-web:prod .
docker run -p 3000:3000 luminalib-web:prod
```

### Build Backend Development Image
```bash
cd backend
docker build --target development -t luminalib-api:dev .
docker run -p 8000:8000 luminalib-api:dev
```

### Build Backend Production Image
```bash
cd backend
docker build --target production -t luminalib-api:prod .
docker run -p 8000:8000 luminalib-api:prod
```

---

## Environment Variables

### .env file settings
```bash
# Docker target selection (used in docker-compose)
DOCKER_TARGET=development    # or 'production'

# API Configuration
API_URL=http://localhost:8000
NEXT_PUBLIC_API_URL=http://localhost:8000

# Database
DB_USER=postgres
DB_PASSWORD=local_dev_pass
DB_NAME=lumina_db

# LLM Configuration
HF_TOKEN=your_huggingface_token
LLM_MODEL_NAME=meta-llama/Meta-Llama-3-8B-Instruct
```

### Using Different Targets
```bash
# Development mode
export DOCKER_TARGET=development
docker compose up --build

# Production mode
export DOCKER_TARGET=production
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

---

## Usage Scenarios

### Local Development
```bash
# Start with hot-reload
./run.sh dev

# In another terminal, watch logs
./run.sh logs --api
./run.sh logs --web

# Access services
# Frontend: http://localhost:3000
# API:      http://localhost:8000
```

### Testing Production Build Locally
```bash
# Build production images
./run.sh build --prod

# Start production environment
export DOCKER_TARGET=production
docker compose up --build

# Verify production behavior
./run.sh status
```

### Building for Registry/Deployment
```bash
# Build with specific tag
docker build --target production -t myregistry/luminalib-web:v1.0 ./frontend
docker build --target production -t myregistry/luminalib-api:v1.0 ./backend

# Push to registry
docker push myregistry/luminalib-web:v1.0
docker push myregistry/luminalib-api:v1.0
```

---

## Advanced Commands

### View Container Status
```bash
./run.sh status
```
Shows all running containers, health status, and service URLs.

### View Logs
```bash
# All services
./run.sh logs

# API only
./run.sh logs --api

# Web only
./run.sh logs --web

# Database only
./run.sh logs --db
```

### Access Container Shells
```bash
# Python shell in API
./run.sh shell --api

# Node shell in Web
./run.sh shell --web

# PostgreSQL shell
./run.sh shell --db
```

### Database Operations
```bash
# Seed initial data
./run.sh seed

# Restart all containers
./run.sh restart

# Stop all containers
./run.sh stop

# Clean everything (removes volumes!)
./run.sh clean
```

---

## Image Size Comparison

| Stage | Frontend | Backend |
|-------|----------|---------|
| dependencies | - | ~800MB |
| development | ~450MB | ~850MB |
| builder | ~550MB | - |
| production | ~200MB | ~400MB |

**Result:** Production images are ~55% smaller than development.

---

## Health Checks

Both Dockerfiles include health checks:

```bash
# Frontend: Checks if Next.js is responding
curl http://localhost:3000

# Backend: Checks API health endpoint
curl http://localhost:8000/api/v1/health
```

View health status:
```bash
docker compose ps
```

---

## Troubleshooting

### Images not updating?
```bash
# Force rebuild without cache
docker compose build --no-cache web api
```

### Wrong target running?
```bash
# Check current environment
echo $DOCKER_TARGET
grep DOCKER_TARGET .env

# Set explicitly before building
export DOCKER_TARGET=production
./run.sh build --prod
```

### Out of disk space?
```bash
# Clean up unused images
docker image prune -a

# Remove unused volumes
docker volume prune
```

### Database connection issues?
```bash
# Check if database is healthy
./run.sh status

# View database logs
./run.sh logs --db

# Restart database
docker compose restart db
```

---

## CI/CD Integration

### GitHub Actions Example
```yaml
- name: Build Production Images
  run: |
    docker build --target production -t myregistry/luminalib-web:latest ./frontend
    docker build --target production -t myregistry/luminalib-api:latest ./backend

- name: Deploy
  run: |
    docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

## Best Practices

✅ **Do:**
- Use `./run.sh dev` for local development
- Use `./run.sh prod` for production-like testing
- Use `--build-arg TARGET=production` for deployment images
- Check `.env` before building
- Run `./run.sh status` after startup

❌ **Don't:**
- Modify production Dockerfile for development
- Use development images in production
- Skip health checks
- Hardcode environment variables
- Mount volumes in production

---

## Additional Resources

- [Frontend README](frontend/README.md) - Frontend-specific setup
- [Backend README](backend/README.md) - Backend-specific setup
- [Deployment Guide](docs/DEPLOYMENT.md) - Production deployment
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues
