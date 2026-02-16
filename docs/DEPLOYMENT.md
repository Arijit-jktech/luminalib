# 🚢 Production Deployment Guide

Deploy LuminaLib to production environments.

## Table of Contents

- [Pre-Deployment Checklist](#pre-deployment-checklist)
- [Environment Setup](#environment-setup)
- [Database Migration](#database-migration)
- [Deployment Steps](#deployment-steps)
- [Monitoring](#monitoring)
- [Backup & Recovery](#backup--recovery)

---

## Pre-Deployment Checklist

Before deploying to production:

- [ ] All tests pass locally
- [ ] Environment variables configured
- [ ] Database backups scheduled
- [ ] Monitoring configured
- [ ] SSL certificates ready
- [ ] Domain DNS configured
- [ ] Rate limiting configured
- [ ] Logging centralized

---

## Environment Setup

### Production Environment Variables

Create `.env.prod`:

```env
# Database
DB_USER=prod_db_user
DB_PASSWORD=<STRONG_PASSWORD_HERE>
DB_NAME=lumina_db_prod

# HuggingFace
HF_TOKEN=hf_<YOUR_PROD_TOKEN>
LLM_MODEL_NAME=meta-llama/Meta-Llama-3-8B-Instruct

# Networking
API_URL=https://api.yourdomain.com
NEXT_PUBLIC_API_URL=https://api.yourdomain.com

# Security
JWT_SECRET=<GENERATE_RANDOM_SECRET>
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Generate Secure Passwords

```bash
# Generate random password
openssl rand -base64 32
# Generate JWT secret
openssl rand -hex 32
```

---

## Database Migration

### Step 1: Backup Development Database

```bash
docker exec lumina_db pg_dump -U postgres lumina_db > backup_dev.sql
```

### Step 2: Set Up Production Database

#### Option A: RDS (AWS)

```bash
# Create RDS instance with pgvector support
aws rds create-db-instance \
  --db-instance-identifier lumina-prod \
  --db-instance-class db.t3.large \
  --engine postgres \
  --engine-version 16
```

Then enable pgvector:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

#### Option B: Self-Hosted PostgreSQL

```bash
# Install PostgreSQL 16 with pgvector
sudo apt-get install postgresql-16
sudo -u postgres psql << EOF
CREATE EXTENSION IF NOT EXISTS vector;
CREATE DATABASE lumina_db_prod;
EOF
```

### Step 3: Restore Data (if migrating)

```bash
psql -h prod-db-host -U prod_user -d lumina_db_prod < backup_dev.sql
```

---

## Deployment Steps

### Step 0: Build Production Images

Use the multi-stage Dockerfile with production target:

```bash
# Build production images (optimized)
./run.sh build --prod

# Or manually:
docker build --target production -t myregistry/luminalib-api:v1.0 ./backend
docker build --target production -t myregistry/luminalib-web:v1.0 ./frontend
```

**Production advantages:**
- Images are ~50% smaller than development
- Frontend: ~200MB (vs ~450MB dev)
- Backend: ~400MB (vs ~850MB dev)
- Multiple workers enabled for better performance
- Non-root user for security
- Health checks included

### Step 1: Prepare Production Compose File

Use `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  db:
    image: pgvector/pgvector:pg16
    container_name: lumina_db_prod
    restart: always
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - pg_data_prod:/var/lib/postgresql/data
    ports: []  # Don't expose publicly
    networks:
      - lumina-net

  api:
    image: lumina_api:prod
    container_name: lumina_api_prod
    restart: always
    environment:
      DATABASE_URL: postgresql://${DB_USER}:${DB_PASSWORD}@db:5432/${DB_NAME}
      HF_TOKEN: ${HF_TOKEN}
      LLM_MODEL_NAME: ${LLM_MODEL_NAME}
    volumes:
      - huggingface_cache_prod:/root/.cache/huggingface
    ports: []  # Behind reverse proxy
    depends_on:
      db:
        condition: service_healthy
    networks:
      - lumina-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  web:
    image: lumina_web:prod
    container_name: lumina_web_prod
    restart: always
    environment:
      NEXT_PUBLIC_API_URL: ${API_URL}
    ports: []
    networks:
      - lumina-net

  nginx:
    image: nginx:alpine
    container_name: lumina_nginx
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
      - web
    networks:
      - lumina-net

networks:
  lumina-net:
    driver: bridge

volumes:
  pg_data_prod:
  huggingface_cache_prod:
```

### Step 2: Build Production Images

```bash
# Build API image
docker build -t lumina_api:prod ./backend

# Build Frontend image
docker build -t lumina_web:prod ./frontend
```

### Step 3: Configure Nginx Reverse Proxy

Create `nginx.conf`:

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    # Backend API
    location /api/ {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # CORS headers
        add_header 'Access-Control-Allow-Origin' 'https://yourdomain.com' always;
        add_header 'Access-Control-Allow-Credentials' 'true' always;
    }
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    # Frontend
    location / {
        proxy_pass http://web:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Step 4: Deploy

```bash
# Load environment
export $(cat .env.prod | xargs)

# Start production stack
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Verify deployment
./run.sh status
curl https://api.yourdomain.com/api/v1/health
```

---

## Monitoring

### Health Checks

```bash
# API health
curl https://api.yourdomain.com/api/v1/health

# Database health
docker exec lumina_db_prod psql -U ${DB_USER} -c "SELECT 1"

# Check all services
docker compose ps
```

### Logging

Configure centralized logging:

```yaml
# docker-compose.prod.yml
services:
  api:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
        labels: "service=api"
```

### Monitoring Stack (Optional)

Add Prometheus + Grafana:

```bash
docker run -d \
  --name prometheus \
  -p 9090:9090 \
  -v /path/to/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus
```

---

## Backup & Recovery

### Automated Backups

```bash
#!/bin/bash
# backup_prod.sh

BACKUP_DIR="/backups/lumina"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
docker exec lumina_db_prod pg_dump -U ${DB_USER} lumina_db_prod \
  | gzip > ${BACKUP_DIR}/db_${DATE}.sql.gz

# Upload to S3
aws s3 cp ${BACKUP_DIR}/db_${DATE}.sql.gz \
  s3://lumina-backups/

# Keep only last 30 days
find ${BACKUP_DIR} -mtime +30 -delete
```

Schedule with cron:
```bash
# Run daily at 2 AM
0 2 * * * /path/to/backup_prod.sh
```

### Recovery Procedure

```bash
# Restore from backup
gunzip -c backup_20260211_020000.sql.gz | \
  psql -h prod-db-host -U ${DB_USER} -d lumina_db_prod

# Verify restore
docker exec lumina_db_prod psql -U ${DB_USER} -d lumina_db_prod -c \
  "SELECT COUNT(*) FROM books;"
```

---

## Scaling

### Horizontal Scaling (Multiple API instances)

```yaml
# docker-compose.prod.yml
services:
  api:
    deploy:
      replicas: 3
    environment:
      WORKERS: 4
```

Update Nginx upstream:
```nginx
upstream api_backend {
    server api_1:8000;
    server api_2:8000;
    server api_3:8000;
}

server {
    location /api/ {
        proxy_pass http://api_backend;
    }
}
```

### Database Optimization

Add indices for common queries:
```sql
CREATE INDEX idx_books_embedding ON books USING ivfflat 
  (embedding vector_cosine_ops) WITH (lists = 100);

CREATE INDEX idx_books_created ON books(created_at DESC);
```

---

## Updating Production

### Zero-Downtime Deployment

```bash
# 1. Build new images
docker build -t lumina_api:v1.1 ./backend

# 2. Update service (rolling restart)
docker service update --image lumina_api:v1.1 lumina_api_prod

# 3. Monitor
docker compose logs -f api
```

---

## Security Checklist

- [ ] SSL/TLS certificates installed
- [ ] Firewall rules configured
- [ ] Database password changed
- [ ] JWT secrets regenerated
- [ ] Environment variables secured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Security headers added
- [ ] Audit logging enabled

---

## Troubleshooting Deployment

**"502 Bad Gateway"**
```bash
# Check backend connectivity
docker compose logs api
curl http://api:8000/api/v1/health
```

**"Connection timeout"**
```bash
# Check network connectivity
docker network inspect lumina-net
```

**"Database connection failed"**
```bash
# Verify RDS/database security groups
# Check environment variables
env | grep DB_
```

---

## Post-Deployment

1. ✅ Verify all endpoints working
2. ✅ Test search functionality
3. ✅ Monitor resource usage
4. ✅ Set up alerts
5. ✅ Document deployment
6. ✅ Create runbook for team

---

**Last Updated:** February 11, 2026
