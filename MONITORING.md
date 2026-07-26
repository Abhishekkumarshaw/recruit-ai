# Monitoring, Logging & Observability Guide

## Overview
This document outlines production monitoring, structured logging, health checks, and error tracking for the RecruitAI platform.

---

## 📊 1. Health Check Endpoints

- **Backend Health Check**: `GET /api/v1/health`
  - Returns `200 OK` with JSON status of Database connectivity, Redis queue, and version info.
- **Frontend Health Check**: Next.js automatically handles root health checks (`/_next/static`).

---

## 📝 2. Structured Logging

- **Format**: JSON-formatted structured log entries emitted to `stdout`.
- **Log Levels**:
  - `INFO`: Normal API requests, async task dispatching, parsing completions.
  - `WARNING`: Failed login attempts, invalid query parameters, fallback LLM responses.
  - `ERROR`: Database connection timeouts, LLM API rate limit errors, worker exceptions.

Example JSON log output:
```json
{
  "timestamp": "2026-07-26T13:25:00.123Z",
  "level": "INFO",
  "logger": "app.ai.orchestrator",
  "message": "Multi-agent evaluation completed",
  "candidate_id": "8f3b21a0-4b92-4d1e-9a11-1234567890ab",
  "score": 8.4
}
```

---

## 📈 3. Recommended APM Tools Integration

1. **Sentry (Error Tracking)**:
   - Install `sentry-sdk` in backend `requirements.txt`.
   - Install `@sentry/nextjs` in frontend dependencies.
   - Captures unhandled exceptions and React ErrorBoundary catches automatically.

2. **Prometheus & Grafana (Metrics)**:
   - Expose `/metrics` using `prometheus-fastapi-instrumentator`.
   - Monitor request throughput (RPS), error rates (5xx status), latency histograms (p95, p99), DB pool connection usage, and Redis queue depth.
