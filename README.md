# RecruitAI — Enterprise AI Recruitment & Resume Screening SaaS

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15.0-black.svg)](https://nextjs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%20%2B%20PGVector-336791.svg)](https://github.com/pgvector/pgvector)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**RecruitAI** is a production-ready, full-stack enterprise recruitment SaaS platform powered by a **Multi-Agent LLM Orchestrator**, **PGVector Semantic Search**, and **Async NLP Resume Parsing**. It automates candidate screening, skill-gap analysis, culture fit evaluation, risk assessment, and role-specific interview question generation.

---

## 🌟 Key Features

* 🤖 **Multi-Agent AI Orchestrator**: Concurrent execution of 5 specialized LLM evaluation agents (`ResumeAnalysis`, `SkillGap`, `CompanyFit`, `HiringRisk`, `InterviewQuestions`) producing unified composite decision scores.
* 🔍 **PGVector Semantic Search**: Natural language vector similarity search using 384-dimensional sentence embeddings.
* 📄 **Async NLP Resume Parser**: Automatic extraction of skills, career history, education, and total YOE from PDF/DOCX files processed asynchronously via ARQ & Redis queues.
* 💼 **Recruiter Workspace & Job Requisitions**: Full candidate detail workspace with 11 specialized tabs, resume viewer, notes history, target job matching, and applicant stage advancement pipeline.
* 📊 **Live Operations Dashboard**: Real-time KPI metrics, hiring funnel visualization, open jobs breakdown, and activity feed.
* 🔒 **Enterprise RBAC & Authentication**: JWT token authentication with role-based permissions (`Admin`, `Recruiter`, `Hiring Manager`, `Candidate`).
* ♿ **Accessible UI (WCAG 2.2 AA)**: Fully responsive Next.js 15 App Router interface built with Tailwind CSS, React Query v5, Zustand, and Sonner toasts.

---

## 🏗️ Architecture & AI Pipeline

```mermaid
graph TD
    User[Recruiter / User] -->|HTTPS / REST| NextJS[Next.js 15 Frontend]
    NextJS -->|JWT Bearer Auth| FastAPI[FastAPI Backend Gateway]
    
    subgraph Async Parsing Pipeline
        FastAPI -->|Enqueue File| Redis[Redis 7 Task Queue]
        Redis -->|Process Job| ARQ[ARQ Background Worker]
        ARQ -->|Extract Text & Vectorize| NLP[spaCy / PGVector NLP Engine]
    end
    
    subgraph Multi-Agent LLM Engine
        FastAPI -->|Analyze Candidate| Orchestrator[AI Orchestrator Engine]
        Orchestrator --> Agent1[Resume Analysis Agent]
        Orchestrator --> Agent2[Skill Gap Agent]
        Orchestrator --> Agent3[Company Fit Agent]
        Orchestrator --> Agent4[Hiring Risk Agent]
        Orchestrator --> Agent5[Interview Questions Agent]
        Agent1 & Agent2 & Agent3 & Agent4 & Agent5 --> Decision[Hiring Decision Agent]
    end
    
    NLP & Decision -->|Store Results| Postgres[(PostgreSQL 16 + PGVector)]
```

---

## 🛠️ Tech Stack

### Backend
* **Framework**: FastAPI (Python 3.12)
* **Database**: PostgreSQL 16 with `pgvector` extension
* **ORM**: Async SQLAlchemy 2.0 + Alembic migrations
* **Queue & Caching**: Redis 7 + ARQ async worker framework
* **Authentication**: Passlib (bcrypt) + PyJWT
* **LLM Integrations**: OpenAI GPT-4o / Gemini 1.5 / Claude 3.5 provider abstraction

### Frontend
* **Framework**: Next.js 15 (App Router) + React 19
* **State Management**: TanStack React Query v5 + Zustand (persisted)
* **Styling**: Tailwind CSS + Shadcn UI + Lucide Icons + Sonner
* **Charts**: Recharts
* **Validation**: React Hook Form + Zod

---

## 📂 Repository Structure

```
Ai_resume/
├── backend/
│   ├── app/
│   │   ├── ai/               # Multi-Agent orchestrator & LLM providers
│   │   ├── auth/             # JWT authentication & permissions
│   │   ├── candidates/       # Candidate CRUD, resume parsing & semantic search
│   │   ├── core/             # Logging, security, Redis & DB config
│   │   ├── jobs/             # Requisitions & Application workflow
│   │   ├── main.py           # FastAPI entrypoint & router registration
│   │   └── worker.py         # ARQ async background task processing
│   ├── migrations/           # Alembic database migrations
│   └── tests/                # Pytest unit & integration test suite (17 tests)
└── frontend/
    ├── src/
    │   ├── app/              # Next.js App Router pages
    │   ├── components/       # Design system UI components & ErrorBoundary
    │   ├── features/         # Candidates, Jobs, and Dashboard modules
    │   ├── hooks/            # React Query & Auth hooks
    │   ├── services/         # Axios API HTTP client layer
    │   ├── store/            # Zustand auth state persistence
    │   └── types/            # TypeScript schemas & API contracts
```

---

## 🚀 Quickstart Guide

### Prerequisites
* Docker & Docker Compose
* Python 3.12+ (for local non-docker dev)
* Node.js 20+ (for local non-docker dev)

### Running with Docker Compose (Recommended)

1. Clone repository:
   ```bash
   git clone https://github.com/yourusername/recruit-ai.git
   cd recruit-ai
   ```

2. Configure Environment Variables:
   ```bash
   cp backend/.env.production.example backend/.env
   cp frontend/.env.production.example frontend/.env
   ```

3. Launch Application Stack:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d --build
   ```

4. Run Database Migrations:
   ```bash
   docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head
   ```

5. Access Application:
   * **Frontend App**: `http://localhost:3000`
   * **API Docs**: `http://localhost:8000/docs`

---

## 🧪 Testing

```bash
# Run backend pytest suite (17 tests)
cd backend
pytest

# Run frontend Next.js linter
cd frontend
npm run lint

# Run frontend production build
cd frontend
npm run build
```

---

## 📄 License
Distributed under the MIT License. See [`LICENSE`](LICENSE) for more information.

---

## 👤 Author
Developed with ❤️ for AI-assisted recruiter workflows.
