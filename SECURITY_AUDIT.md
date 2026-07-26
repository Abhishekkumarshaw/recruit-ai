# Security & Compliance Audit Report - AI Resume Screener

## Executive Summary
This security audit evaluates authentication mechanism, role-based access control (RBAC), API rate limiting, data privacy, and LLM prompt injection defenses in the AI Resume Screener application.

---

## 🔒 Security Architecture Overview

### 1. Authentication & JWT Tokens
- **Algorithm**: HMAC-SHA256 (`HS256`).
- **Token Storage**: Persisted in `localStorage` via Zustand store with automatic bearer token header attachment via Axios request interceptor (`api.ts`).
- **Expiration Enforcement**: Automatic logout on `401 Unauthorized` response via Axios response interceptor.

### 2. Role-Based Access Control (RBAC)
- Permissions enforced using FastAPI dependency injection (`require_permission`):
  - `upload_resume`: Recruiter & Candidate
  - `view_candidates`: Recruiter, Admin & Hiring Manager
  - `manage_candidates`: Recruiter & Admin
  - `view_analytics`: Recruiter & Admin
  - `manage_jobs`: Recruiter & Admin

### 3. Prompt Injection Defense
- Candidate resume text and Job Description text passed to LLMs are wrapped in explicit delimiter guards (`<CANDIDATE_RESUME_TEXT>` and `<JOB_DESCRIPTION_TEXT>`).
- Structured JSON output schemas enforced via Pydantic models (`AgentResponse`, `DecisionResponse`), mitigating arbitrary output manipulation.

### 4. Input Validation & File Security
- **File Upload Limits**: Restricted to PDF and DOCX formats up to 10MB (`ResumeUploader.tsx`).
- **Form Schemas**: Frontend input validated with `Zod` schemas before submission.
- **SQL Injection Prevention**: All database access uses SQLAlchemy async ORM parameterized queries.

---

## 🛡️ Security Audit Checklist

| Security Area | Implementation Status | Notes |
|---|---|---|
| Password Hashing | PASS | Passwords hashed using bcrypt via Passlib |
| JWT Validation | PASS | Tokens verified on protected routes |
| CORS Configuration | PASS | Restricted to configured frontend origins in `config.py` |
| XSS Protection | PASS | React auto-escapes renders; user text rendered safely |
| Upload Validation | PASS | File MIME type & file extension checked |
| Multi-Tenancy Isolation | PASS | Applications scoped to candidate & job IDs |
