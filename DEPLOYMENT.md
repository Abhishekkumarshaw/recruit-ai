# Deployment Guide - AI Resume Screener

This guide provides instructions for deploying the AI Resume Screener application to production using Docker Compose, Kubernetes, or standalone cloud instances (AWS / GCP / Vercel + Railway).

---

## 🏗️ Architecture & Deployment Overview

The application consists of 5 primary services:
1. **Frontend**: Next.js 15 container or Vercel static/SSR deployment.
2. **Backend API**: FastAPI application served by Uvicorn.
3. **Database**: PostgreSQL 16 with `pgvector` extension enabled.
4. **Cache & Queue**: Redis 7 for session caching & ARQ job queues.
5. **Background Worker**: Python ARQ process executing async NLP resume parsing and embedding generation.

---

## 🐳 Docker Compose Deployment (Recommended for On-Prem / Single Instance)

### 1. Environment Configuration

Copy `.env.example` to `.env` in the root directory and configure production secrets:

```env
# Database
POSTGRES_USER=ai_resume_user
POSTGRES_PASSWORD=super_secret_db_password
POSTGRES_DB=ai_resume_db
DATABASE_URL=postgresql+asyncpg://ai_resume_user:super_secret_db_password@postgres:5432/ai_resume_db

# Redis
REDIS_URL=redis://redis:6379/0

# JWT Security
SECRET_KEY=change_this_to_a_secure_64_character_random_string_in_production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# LLM Providers
OPENAI_API_KEY=sk-proj-...
GEMINI_API_KEY=AIzaSy...

# Frontend URL (CORS)
CORS_ORIGINS=["https://app.yourdomain.com","http://localhost:3000"]
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api/v1
```

### 2. Launching Services with Docker Compose

```bash
docker-compose -f docker-compose.yml up -d --build
```

### 3. Running Database Migrations

```bash
docker-compose exec backend alembic upgrade head
```

---

## ☁️ Cloud Deployment Architecture

### Frontend Deployment (Vercel)
1. Import repository into Vercel.
2. Set root directory to `frontend`.
3. Configure environment variable: `NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api/v1`.
4. Deploy!

### Backend & Worker Deployment (Railway / Render / AWS ECS)
1. Deploy PostgreSQL with `pgvector` extension.
2. Deploy Redis instance.
3. Deploy FastAPI container pointing to PostgreSQL & Redis.
4. Deploy worker process command: `arq app.worker.WorkerSettings`.

---

## 🔒 Security Hardening Checklist Before Go-Live

- [ ] Change `SECRET_KEY` in `.env` to high-entropy random key.
- [ ] Set `DEBUG=False` in backend configuration.
- [ ] Configure HTTPS/TLS using Nginx reverse proxy or cloud load balancer.
- [ ] Set explicit domain origins in `CORS_ORIGINS`.
- [ ] Verify `pgvector` extension is active: `CREATE EXTENSION IF NOT EXISTS vector;`.
- [ ] Ensure DB backup schedule is active.
