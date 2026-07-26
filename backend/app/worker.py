import asyncio
from arq import worker
from arq.connections import RedisSettings

from app.config import get_settings
from app.ai.orchestrator import AIOrchestrator
from app.ai.schemas import AnalysisContext
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

async def run_candidate_analysis_task(ctx, context_dict: dict):
    """
    ARQ Task to run the full candidate analysis pipeline asynchronously.
    """
    logger.info(f"Starting async candidate analysis task...")
    try:
        context = AnalysisContext(**context_dict)
        orchestrator = AIOrchestrator()
        result = await orchestrator.analyze_candidate_sync(context)
        
        # Save to database
        from app.database import async_session_maker
        async with async_session_maker() as session:
            from app.jobs.models import JobApplication
            from app.ai.models import AIAnalysis
            from sqlalchemy import select
            
            # Find the job application
            stmt = select(JobApplication).where(
                JobApplication.job_id == context.job_id,
                JobApplication.candidate_id == context.candidate_id
            )
            db_result = await session.execute(stmt)
            application = db_result.scalar_one_or_none()
            
            if not application:
                logger.error(f"Application not found for candidate {context.candidate_id} and job {context.job_id}")
                return
                
            # Create AIAnalysis
            decision_data = result["decision"]
            analysis = AIAnalysis(
                application_id=application.id,
                overall_score=decision_data.get("score"),
                full_report=result
            )
            
            session.add(analysis)
            await session.commit()
            
            logger.info(f"Successfully saved AI Analysis for application {application.id}")
            
        return result
    except Exception as e:
        logger.error(f"Async candidate analysis failed: {str(e)}")
        raise

class WorkerSettings:
    """
    Settings for the ARQ worker.
    Run with: `arq app.worker.WorkerSettings`
    """
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
    functions = [run_candidate_analysis_task]
    max_jobs = 10
