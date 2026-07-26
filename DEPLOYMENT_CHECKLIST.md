# Master Production Deployment Checklist

## Pre-Deployment Verification Checklist

### 1. Environment & Security Secrets
- [ ] Production `.env.production` files configured for both frontend and backend.
- [ ] `SECRET_KEY` in backend generated using high-entropy random string (e.g. `openssl rand -hex 32`).
- [ ] `DEBUG=False` confirmed in production backend configuration.
- [ ] `CORS_ORIGINS` strictly limited to authorized production frontend domains.
- [ ] OpenAI and Gemini API keys active with sufficient quotas.

### 2. Database & Data Store
- [ ] PostgreSQL 16 server running with `pgvector` extension enabled (`CREATE EXTENSION IF NOT EXISTS vector;`).
- [ ] Alembic production migrations executed (`alembic upgrade head`).
- [ ] Redis 7 server online with password authentication and persistence enabled.

### 3. Automated Test Verification
- [ ] All 17 backend pytest cases pass (`pytest`).
- [ ] Frontend Next.js build succeeds with zero errors (`npm run build`).
- [ ] Next.js linter completes cleanly (`npm run lint`).

### 4. Background Workers & Services
- [ ] FastAPI backend running with production WSGI workers (`uvicorn app.main:app --workers 4`).
- [ ] ARQ worker process running (`arq app.worker.WorkerSettings`).
- [ ] Uploads directory created with write permissions (`/app/uploads`).

### 5. Post-Deployment Smoke Test
- [ ] Test User Login & JWT Token issuance.
- [ ] Test Candidate Resume upload & NLP parsing.
- [ ] Test Multi-Agent AI evaluation run (`POST /api/v1/ai/analyze-all`).
- [ ] Test PGVector Semantic Search.
- [ ] Test Application Stage advancement.
