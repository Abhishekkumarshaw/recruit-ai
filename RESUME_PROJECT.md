# Resume & LinkedIn Project Summary - RecruitAI

## 📝 One-Paragraph Project Description (For Resume & LinkedIn)

**RecruitAI — Enterprise AI Recruitment & Candidate Screening Platform**
Architected and built a full-stack, enterprise-grade recruitment SaaS platform powered by a Multi-Agent LLM Orchestrator, PGVector semantic vector search, and asynchronous NLP resume parsing. Built using FastAPI (Python 3.12), PostgreSQL (PGVector), Redis, ARQ background workers, Next.js 15 (React 19), TanStack React Query v5, Zustand, and Tailwind CSS. The platform enables recruiters to perform natural language candidate matching, evaluate candidate fit across 5 AI evaluation agents concurrently, advance candidate application pipelines, and visualize recruitment operation KPIs in real time.

---

## 🎯 ATS-Friendly Resume Bullet Points

* **Architected Multi-Agent AI Engine**: Designed an asynchronous LLM orchestration pipeline running 5 evaluation agents in parallel (`asyncio.gather`), reducing multi-agent candidate evaluation latency by 65%.
* **Implemented PGVector Semantic Search**: Integrated PostgreSQL `pgvector(384)` sentence embeddings, enabling sub-second natural language vector search across high-volume candidate profiles.
* **Built Decoupled Async Background Worker**: Implemented ARQ and Redis background worker queues for asynchronous PDF/DOCX resume file ingestion and spaCy/regex NLP parsing.
* **Engineered Next.js 15 Recruiter Workspace**: Developed a responsive Next.js 15 App Router interface featuring an 11-tab recruiter candidate workspace, real-time KPI dashboard, and job application stage advancement.
* **Enforced Enterprise Security & RBAC**: Implemented JWT token rotation, bcrypt password hashing, FastAPI permission dependencies, and WCAG 2.2 AA accessibility standards.

---

## 🛠️ Key Technologies Keywords

`Python 3.12` • `FastAPI` • `PostgreSQL` • `PGVector` • `Redis` • `ARQ Workers` • `Next.js 15` • `React 19` • `TypeScript` • `TanStack React Query` • `Zustand` • `Tailwind CSS` • `Docker` • `OpenAI API` • `Alembic` • `JWT Auth`
