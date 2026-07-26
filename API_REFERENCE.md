# API Reference Specification - AI Resume Screener

Base URL: `/api/v1`

---

## 🔐 Authentication Endpoints

### `POST /auth/register`
Create a new user account.
- **Request Body**:
  ```json
  {
    "email": "recruiter@company.com",
    "password": "SecurePassword123!",
    "full_name": "Jane Smith",
    "role": "recruiter"
  }
  ```
- **Response** (`201 Created`): Returns token pair and user profile object.

### `POST /auth/login`
Authenticate user credentials.
- **Request Body**:
  ```json
  {
    "email": "recruiter@company.com",
    "password": "SecurePassword123!"
  }
  ```
- **Response** (`200 OK`): `access_token`, `refresh_token`, `token_type`, `user`.

---

## 👤 Candidate Endpoints

### `POST /candidates/upload-resume`
Upload resume file (PDF/DOCX) for NLP extraction.
- **Form Data**: `file` (multipart/form-data), optional `job_id`.
- **Response** (`201 Created`): Parsed candidate object and details.

### `GET /candidates`
List candidates with search and filtering.
- **Query Parameters**: `page` (int), `page_size` (int), `search` (string), `skills` (comma-separated), `min_experience` (float), `is_parsed` (bool).

### `GET /candidates/{candidate_id}`
Retrieve full candidate profile details.

### `GET /candidates/search/semantic`
Perform PGVector natural language semantic search.
- **Query Parameters**: `query` (string), `limit` (int).

### `GET /candidates/stats/overview`
Get aggregate candidate analytics.

---

## 💼 Job Endpoints

### `GET /jobs`
List job requisitions.

### `POST /jobs`
Create a new job requisition.

### `GET /jobs/{job_id}/applications`
List candidate applications for a job requisition.

### `PATCH /applications/{application_id}`
Update candidate application status (`screening`, `shortlisted`, `interview`, `offered`, `hired`, `rejected`).

---

## 🤖 AI Multi-Agent Endpoints

### `POST /ai/analyze-all`
Trigger complete multi-agent orchestrator pipeline.
- **Request Body**:
  ```json
  {
    "candidate_id": "uuid",
    "job_id": "uuid",
    "candidate_text": "text",
    "job_text": "text"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "candidate_id": "uuid",
    "job_id": "uuid",
    "reports": {
      "resume": { "score": 8.5, "confidence": 0.9, "explanation": "...", "evidence": [], "recommendations": [] },
      "skill_gap": { "score": 7.8, "confidence": 0.85, ... },
      "company_fit": { "score": 9.0, ... },
      "hiring_risk": { "score": 8.0, ... },
      "interview": { "score": 8.8, ... }
    },
    "decision": {
      "decision": "Hire",
      "score": 8.4,
      "confidence": 0.9,
      "explanation": "..."
    }
  }
  ```
