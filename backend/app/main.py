from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import time
from sqlalchemy import text

from app.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import get_logger
from app.database import close_db, engine

# Import routers
from app.ai.router import router as ai_router
from app.jobs.router import router as jobs_router
from app.candidates.router import router as candidates_router
from app.auth.router import router as auth_router, user_router

logger = get_logger(__name__)
settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    logger.info(f"Starting up {settings.PROJECT_NAME} Backend...")
    yield
    logger.info("Shutting down backend. Closing database connections...")
    await close_db()
    logger.info("Shutdown complete.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise AI Recruitment SaaS Backend API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Exception Handlers
register_exception_handlers(app)

# Register Routers
api_prefix = settings.API_V1_STR
app.include_router(ai_router) # AI router already has prefix built-in
app.include_router(jobs_router, prefix=api_prefix)
app.include_router(candidates_router, prefix=api_prefix)
app.include_router(auth_router, prefix=api_prefix)
app.include_router(user_router, prefix=api_prefix)

# --- Health Endpoints ---

@app.get("/live", tags=["Health"])
async def liveness_probe():
    """Kubernetes liveness probe. If it returns 200, the container is running."""
    return {"status": "alive", "timestamp": time.time()}

@app.get("/ready", tags=["Health"])
async def readiness_probe():
    """
    Kubernetes readiness probe. 
    Returns 200 if the application is fully ready to accept traffic (e.g., DB connected).
    """
    try:
        # Perform a lightweight DB ping
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        logger.error(f"Readiness probe failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable (DB unreachable)")

@app.get("/health", tags=["Health"])
async def health_check():
    """General health check returning application metadata."""
    return {
        "project": settings.PROJECT_NAME,
        "environment": "production" if settings.is_production else "development",
        "status": "healthy"
    }
