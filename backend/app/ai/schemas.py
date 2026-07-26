from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field
from enum import Enum

class AgentResponse(BaseModel):
    """
    Standardized response model for all AI Agents.
    """
    score: float = Field(..., description="A score from 0.0 to 10.0 evaluating the specific domain.")
    confidence: float = Field(..., description="Confidence level of the agent from 0.0 to 1.0.")
    explanation: str = Field(..., description="Detailed explanation of the score and findings.")
    evidence: List[str] = Field(default_factory=list, description="Specific quotes or facts supporting the evaluation.")
    recommendations: List[str] = Field(default_factory=list, description="Actionable recommendations based on the findings.")

class HiringDecision(str, Enum):
    STRONG_HIRE = "Strong Hire"
    HIRE = "Hire"
    BORDERLINE = "Borderline"
    REJECT = "Reject"

class DecisionResponse(AgentResponse):
    """
    Standardized response for the final hiring decision.
    """
    decision: HiringDecision = Field(..., description="The categorical final hiring decision.")

class AnalysisContext(BaseModel):
    """
    Context passed to agents for analysis.
    """
    candidate_id: str
    job_id: str
    candidate_text: str
    job_text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class AIAnalysisRequest(BaseModel):
    """
    Payload for AI analysis API endpoints.
    """
    candidate_id: str = Field(..., description="Unique identifier for the candidate")
    job_id: str = Field(..., description="Unique identifier for the job")
    candidate_text: str = Field(..., description="Full text of the candidate's resume/profile")
    job_text: str = Field(..., description="Full text of the job description")

    def to_context(self) -> AnalysisContext:
        return AnalysisContext(
            candidate_id=self.candidate_id,
            job_id=self.job_id,
            candidate_text=self.candidate_text,
            job_text=self.job_text
        )
