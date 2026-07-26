# Production Rollback Strategy & Emergency Plan

## Overview
This document specifies step-by-step procedures to revert production deployments in the event of critical failures or regressions.

---

## 🔁 1. Database Migration Rollback (Alembic)

To rollback the most recent database migration version:

```bash
# Rollback single migration step
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade -1

# Rollback to specific migration revision ID
docker-compose -f docker-compose.prod.yml exec backend alembic downgrade <revision_id>
```

---

## 🐳 2. Container Image Rollback (Docker Compose / Cloud)

If deploying via Docker Compose:

1. Update `.env` or `docker-compose.prod.yml` to reference the previous stable Docker image tag (e.g. `v1.0.1` instead of `v1.0.2`).
2. Relaunch containers:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d --force-recreate
   ```

If deploying via Vercel / Railway:
1. In Vercel Dashboard → Deployments → Select previous successful build → Click **Promote to Production**.
2. In Railway Dashboard → Service → History → Select previous deployment → Click **Rollback**.

---

## 💾 3. Database Restoration from Backup

If data corruption occurs:

```bash
# Restore PostgreSQL database from latest daily SQL dump
cat backup_2026_07_25.sql | docker-compose -f docker-compose.prod.yml exec -T db psql -U recruitai_admin -d recruitai_prod
```
