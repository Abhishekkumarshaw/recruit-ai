import asyncio
from typing import Dict, Any, Optional
import json

from app.core.logging import get_logger
from app.ai.schemas import AnalysisContext, AgentResponse, DecisionResponse
from app.ai.agents import AgentRegistry
from app.core.redis import get_arq_pool

logger = get_logger(__name__)

class AIOrchestrator:
    """
    Coordinates the execution of multiple specialized AI agents.
    """
    def __init__(self, provider_name: str = None):
        self.provider_name = provider_name
        self.decision_agent = AgentRegistry.get_agent("hiring_decision", provider_name)
        
    async def analyze_candidate_sync(self, context: AnalysisContext) -> Dict[str, Any]:
        """
        Synchronous workflow (from the perspective of the caller):
        1. Run all base agents concurrently.
        2. Pass results to decision agent.
        3. Return unified result.
        """
        logger.info(f"Starting orchestration for candidate: {context.candidate_id}, job: {context.job_id}")
        
        base_agents = AgentRegistry.get_all_base_agents(self.provider_name)
        
        # Execute base agents concurrently
        tasks = []
        agent_names = []
        for name, agent in base_agents.items():
            tasks.append(agent.analyze(context))
            agent_names.append(name)
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        reports: Dict[str, AgentResponse] = {}
        for name, result in zip(agent_names, results):
            if isinstance(result, Exception):
                logger.error(f"Agent {name} failed with exception: {result}")
                reports[name] = AgentResponse(
                    score=0.0,
                    confidence=0.0,
                    explanation=f"Agent failed: {str(result)}",
                    evidence=[],
                    recommendations=["Retry or manual review"]
                )
            else:
                reports[name] = result

        # Enrich context with reports for the decision agent
        context.metadata["agent_reports"] = reports
        
        # Run final decision agent
        decision_report = await self.decision_agent.analyze(context)
        
        return {
            "candidate_id": context.candidate_id,
            "job_id": context.job_id,
            "reports": {k: v.model_dump() for k, v in reports.items()},
            "decision": decision_report.model_dump()
        }

    async def analyze_candidate_async(self, context: AnalysisContext) -> Optional[str]:
        """
        Submits the analysis task to an ARQ queue.
        """
        try:
            arq_pool = await get_arq_pool()
            job = await arq_pool.enqueue_job(
                "run_candidate_analysis_task",
                context.model_dump()
            )
            return job.job_id
        except Exception as e:
            logger.error(f"Failed to enqueue analysis task: {e}")
            raise
