# ⚡ LuminaLib Quick Start Guide

Get LuminaLib running in 5 minutes.

## Prerequisites

- ✅ Docker & Docker Compose installed
- ✅ Hugging Face access token (for Llama 3)
- ✅ 16GB+ RAM (for ML models)
- ✅ ~10GB disk space (for model downloads)

---

## Step 1: Clone & Navigate

```bash
cd /home/projects/luminalib
```

---

## Step 2: Configure Environment

Update [.env](.env) with your credentials:

```env
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_NAME=lumina_db
HF_TOKEN=hf_your_huggingface_token_here
LLM_MODEL_NAME=meta-llama/Meta-Llama-3-8B-Instruct
API_URL=http://localhost:8000
```

**Getting HF Token:**
1. Go to [huggingface.co](https://huggingface.co)
2. Sign in → Settings → Access Tokens → New token
3. Create token with "Read" access
4. Accept Llama 3 model license [here](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct)

---

## Step 3: Start Development Stack

```bash
chmod +x run.sh
./run.sh dev
```

This will:
- ✅ Build development Docker images (with hot-reload)
- ✅ Start PostgreSQL database
- ✅ Start FastAPI backend
- ✅ Start Next.js frontend
- ✅ Enable code hot-reload for both services

**First startup takes 2-5 minutes** (downloading AI models)

💡 **Tip:** See [DOCKER_GUIDE.md](../DOCKER_GUIDE.md) for multi-stage build details and production deployment

---

## Step 4: Verify Installation

### Check Services
```bash
./run.sh status
```

### View Logs
```bash
# All services
./run.sh logs

# API only
./run.sh logs --api

# Web only
./run.sh logs --web
```

### Check Health
```bash
curl http://localhost:8000/api/v1/health
```

---

## Step 5: Seed Sample Data

```bash
./run.sh seed
```

This populates the database with 3 sample books.

---

## 🎉 Success!

Your LuminaLib is running:

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:3000 |
| **Backend API** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/docs |
| **Database** | localhost:5432 |

---

## 📝 First Test

### Test Search
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": "cosmic exploration", "limit": 5}'
```

### Open Frontend
Navigate to http://localhost:3000 and search for books!

---

## 🛑 Stopping

```bash
./run.sh stop
```

---

## ⚠️ Common Issues

**Issue:** "Connection refused to database"
```bash
# Solution: Wait 30 seconds for DB to initialize, then retry
./run.sh dev
```

**Issue:** "Out of memory (OOM)"
```bash
# Solution: Increase Docker memory to 16GB+
# Docker Desktop → Settings → Resources → Memory
```

**Issue:** "HF_TOKEN: 401 Unauthorized"
```bash
# Solution: Verify token in .env and accept model license
```

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for more issues.

---

## 📚 Next Steps

- Read [ARCHITECTURE.md](../ARCHITECTURE.md) for system design
- Read [DATABASE.md](../database.md) for database details
- Read [API_REFERENCE.md](./API_REFERENCE.md) for API endpoints
- Check [DEPLOYMENT.md](./DEPLOYMENT.md) for production setup

---

**Need help?** Check [INDEX.md](./INDEX.md) for full documentation.
