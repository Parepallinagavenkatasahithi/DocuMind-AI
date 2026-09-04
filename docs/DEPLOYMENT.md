# Docker & Production Deployment Guide

## Docker Compose Production Setup

Run the full stack (Frontend + FastAPI + PostgreSQL + Redis):

```bash
docker-compose up -d --build
```

Health check:
```bash
curl http://localhost:8000/health
```
