# Multi-stage Dockerfile for DocuMind AI

# Stage 1: Build Frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Production Backend & Static Server
FROM python:3.11-slim AS runner

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements & install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application
COPY backend ./backend
COPY scripts ./scripts
COPY sample_data ./sample_data
COPY pyproject.toml .
COPY README.md .

# Copy built frontend assets to backend static folder
COPY --from=frontend-builder /app/frontend/dist ./backend/app/static

# Create storage directory
RUN mkdir -p storage

EXPOSE 8000

ENV ENVIRONMENT=production
ENV PYTHONPATH=/app/backend

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
