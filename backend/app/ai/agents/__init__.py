from typing import Dict, Type

from .base import BaseAgent
from .resume_analysis import ResumeAnalysisAgent
from .skill_gap import SkillGapAnalysisAgent
from .interview import InterviewQuestionAgent
from .hiring_risk import HiringRiskAgent
from .company_fit import CompanyFitAgent
from .hiring_decision import HiringDecisionIntelligenceAgent

class AgentRegistry:
    """Registry to load and retrieve agents dynamically."""
    _agents: Dict[str, Type[BaseAgent]] = {
        "resume": ResumeAnalysisAgent,
        "skill_gap": SkillGapAnalysisAgent,
        "interview": InterviewQuestionAgent,
        "hiring_risk": HiringRiskAgent,
        "company_fit": CompanyFitAgent,
        "hiring_decision": HiringDecisionIntelligenceAgent
    }

    @classmethod
    def get_agent(cls, name: str, provider_name: str = None) -> BaseAgent:
        if name not in cls._agents:
            raise ValueError(f"Agent '{name}' not found in registry.")
        return cls._agents[name](provider_name=provider_name)
    
    @classmethod
    def get_all_base_agents(cls, provider_name: str = None) -> Dict[str, BaseAgent]:
        """Get all agents except the final decision agent."""
        return {
            k: v(provider_name=provider_name) 
            for k, v in cls._agents.items() 
            if k != "hiring_decision"
        }

__all__ = [
    "BaseAgent",
    "AgentRegistry",
    "ResumeAnalysisAgent",
    "SkillGapAnalysisAgent",
    "InterviewQuestionAgent",
    "HiringRiskAgent",
    "CompanyFitAgent",
    "HiringDecisionIntelligenceAgent"
]
