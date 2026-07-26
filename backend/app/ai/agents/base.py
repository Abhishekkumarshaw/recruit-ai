import json
from abc import ABC, abstractmethod
from typing import Dict, Any

from app.core.logging import get_logger
from app.ai.schemas import AgentResponse, AnalysisContext
from app.ai.providers import ModelRouter

logger = get_logger(__name__)

class BaseAgent(ABC):
    """
    Abstract base class for all specialized AI Agents.
    """
    def __init__(self, provider_name: str = None):
        self.provider = ModelRouter.get_provider(provider_name)
        
    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the agent."""
        pass
        
    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """System prompt defining the agent's persona and instructions."""
        pass

    async def analyze(self, context: AnalysisContext) -> AgentResponse:
        """
        Execute the agent's analysis based on the context.
        """
        user_prompt = self._build_user_prompt(context)
        
        logger.info(f"Agent '{self.name}' starting analysis for candidate {context.candidate_id}")
        
        try:
            response = await self.provider.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                response_format="json_object",
                max_tokens=1500,
                temperature=0.2
            )
            
            content = response.get("content", {})
            if isinstance(content, str):
                try:
                    content = json.loads(content)
                except json.JSONDecodeError:
                    raise ValueError(f"Agent '{self.name}' did not return valid JSON.")
            
            # Validate with Pydantic
            agent_response = AgentResponse(**content)
            return agent_response
            
        except Exception as e:
            logger.error(f"Agent '{self.name}' failed: {str(e)}")
            # Return a fallback response so the orchestrator can continue
            return AgentResponse(
                score=0.0,
                confidence=0.0,
                explanation=f"Analysis failed due to an internal error: {str(e)}",
                evidence=[],
                recommendations=["Manual review required."]
            )

    def _build_user_prompt(self, context: AnalysisContext) -> str:
        """
        Constructs the prompt containing the candidate and job data.
        Can be overridden by subclasses if needed.
        """
        return f"""
        Analyze the following candidate against the provided job description.
        
        JOB DESCRIPTION:
        {context.job_text}
        
        CANDIDATE PROFILE:
        {context.candidate_text}
        
        Provide your response exactly matching the required JSON schema.
        """
