# ============================================================================
# Build argument for selecting environment (development or production)
# Usage: docker build --build-arg TARGET=production .
# ============================================================================
ARG TARGET=development

# ============================================================================
# STAGE 1: BASE - Common dependencies
# ============================================================================
FROM python:3.14-slim AS base

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_PROGRESS_BAR=off

# Install minimal system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl \
  && rm -rf /var/lib/apt/lists/*

# ============================================================================
# STAGE 2: BUILDER - Install Python dependencies with caching
# ============================================================================
FROM base AS builder

# Copy requirements first (better caching)
COPY requirements.txt .

# Use BuildKit cache mount for pip
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --prefix=/install --no-cache-dir -r requirements.txt

# ============================================================================
# STAGE 3: DEVELOPMENT - With reload for local dev
# ============================================================================
FROM base AS development

ENV NODE_ENV=development

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source code
COPY src/ ./src/

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ============================================================================
# STAGE 4: PRODUCTION - Optimized runtime
# ============================================================================
FROM base AS production

ENV NODE_ENV=production

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy source code
COPY src/ ./src/

# Security: Run as non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

# ============================================================================
# FINAL STAGE: Select dev or prod based on build argument
# ============================================================================
FROM ${TARGET}
