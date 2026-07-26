from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any

from app.core.logging import get_logger
from app.ai.orchestrator import AIOrchestrator
from app.ai.schemas import AIAnalysisRequest, AgentResponse, DecisionResponse
from app.ai.agents import AgentRegistry

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/ai", tags=["AI Orchestrator"])

def get_orchestrator() -> AIOrchestrator:
    """Dependency injection for the orchestrator."""
    return AIOrchestrator()

@router.post("/resume-analysis", response_model=AgentResponse)
async def analyze_resume(request: AIAnalysisRequest):
    """Analyze a candidate's resume against a job description."""
    try:
        agent = AgentRegistry.get_agent("resume")
        return await agent.analyze(request.to_context())
    except Exception as e:
        logger.error(f"Resume analysis failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI analysis failed")

@router.post("/skill-gap", response_model=AgentResponse)
async def analyze_skill_gap(request: AIAnalysisRequest):
    """Analyze skill gaps between the candidate and the job."""
    try:
        agent = AgentRegistry.get_agent("skill_gap")
        return await agent.analyze(request.to_context())
    except Exception as e:
        logger.error(f"Skill gap analysis failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI analysis failed")

@router.post("/interview-questions", response_model=AgentResponse)
async def generate_interview_questions(request: AIAnalysisRequest):
    """Generate targeted interview questions based on the candidate's profile."""
    try:
        agent = AgentRegistry.get_agent("interview")
        return await agent.analyze(request.to_context())
    except Exception as e:
        logger.error(f"Interview questions generation failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI analysis failed")

@router.post("/hiring-risk", response_model=AgentResponse)
async def analyze_hiring_risk(request: AIAnalysisRequest):
    """Evaluate hiring risks for the candidate."""
    try:
        agent = AgentRegistry.get_agent("hiring_risk")
        return await agent.analyze(request.to_context())
    except Exception as e:
        logger.error(f"Hiring risk analysis failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI analysis failed")

@router.post("/company-fit", response_model=AgentResponse)
async def analyze_company_fit(request: AIAnalysisRequest):
    """Evaluate cultural and company fit."""
    try:
        agent = AgentRegistry.get_agent("company_fit")
        return await agent.analyze(request.to_context())
    except Exception as e:
        logger.error(f"Company fit analysis failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI analysis failed")

@router.post("/hiring-decision", response_model=DecisionResponse)
async def generate_hiring_decision(request: AIAnalysisRequest, orchestrator: AIOrchestrator = Depends(get_orchestrator)):
    """
    Generate a final hiring decision. 
    This endpoint runs the full orchestration synchronously under the hood, 
    so it may take significant time. It returns only the decision portion.
    """
    try:
        full_result = await orchestrator.analyze_candidate_sync(request.to_context())
        return DecisionResponse(**full_result["decision"])
    except Exception as e:
        logger.error(f"Hiring decision failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI orchestration failed")

@router.post("/analyze-all", response_model=Dict[str, Any])
async def run_full_analysis(request: AIAnalysisRequest, orchestrator: AIOrchestrator = Depends(get_orchestrator)):
    """
    Runs all agents and the decision orchestrator synchronously, returning the full report.
    """
    try:
        return await orchestrator.analyze_candidate_sync(request.to_context())
    except Exception as e:
        logger.error(f"Full analysis failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AI orchestration failed")
