# Portfolio Deep Dive - RecruitAI SaaS Platform

## 📌 Executive Summary
**RecruitAI** is an enterprise-grade AI recruitment SaaS platform built to automate high-volume resume parsing, multi-agent candidate scoring, culture fit evaluation, and semantic vector searching. Designed for modern recruitment operations, it combines an asynchronous FastAPI backend, PostgreSQL with PGVector embeddings, Redis task queues, and an accessible Next.js 15 App Router dashboard.

---

## 🏆 Key Technical Achievements

1. **Multi-Agent LLM Orchestration**:
   - Designed a multi-agent AI pipeline using `asyncio.gather(*tasks, return_exceptions=True)` to execute 5 evaluation agents concurrently (`ResumeAnalysis`, `SkillGap`, `CompanyFit`, `HiringRisk`, `InterviewQuestions`).
   - Implemented a composite decision agent that synthesizes reports into unified recommendation badges ("Strong Hire", "Hire", "Borderline", "Reject").

2. **PGVector Semantic Search**:
   - Integrated PostgreSQL `pgvector` extension with 384-dimensional sentence embeddings to allow recruiters to search candidates using natural language (e.g., *"Senior Python developer with AWS and Kubernetes experience"*).

3. **Async Background Parsing**:
   - Built a decoupled background worker architecture using ARQ and Redis.
   - Resume PDF/DOCX file uploads trigger async text extraction and NLP parsing without blocking API request workers.

4. **11-Tab Recruiter Workspace**:
   - Engineered an interactive candidate detail workspace featuring profile summary, resume document viewer & downloader, AI orchestrator trigger, sub-agent cards, persisted recruiter notes, and activity timeline logs.

---

## 📐 System Architecture & Design Choices

```
   ┌────────────────────────────────────────────────────────────┐
   │             Next.js 15 App Router Frontend                 │
   │      (React 19 / TanStack Query v5 / Zustand / Tailwind)   │
   └─────────────────────────────┬──────────────────────────────┘
                                 │ REST API + JWT Bearer
                                 ▼
   ┌────────────────────────────────────────────────────────────┐
   │              FastAPI Async API Gateway                     │
   │    Auth | Candidates | Jobs | AI Orchestrator | Router     │
   └──────────────┬──────────────────────────────┬──────────────┘
                  │                              │
                  ▼                              ▼
   ┌─────────────────────────────┐  ┌───────────────────────────┐
   │ PostgreSQL 16 + PGVector    │  │ ARQ Worker Daemon + Redis │
   │ Candidate & Job Embeddings  │  │ Async NLP Resume Parsing  │
   └─────────────────────────────┘  └───────────────────────────┘
```

---

## 💡 Engineering Challenges & Solutions Solved

- **Challenge**: LLM API latency causing slow response times during candidate evaluation.
  - **Solution**: Executed base evaluation agents concurrently in parallel using Python `asyncio.gather`, reducing multi-agent evaluation latency by ~65%.
- **Challenge**: State management synchronization between paginated list views and candidate detail updates.
  - **Solution**: Leveraged TanStack React Query v5 query key factories (`candidateKeys`, `jobKeys`) for targeted cache invalidations on mutations.
