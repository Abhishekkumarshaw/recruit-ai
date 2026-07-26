import pytest
import asyncio
import json
from unittest.mock import MagicMock, AsyncMock, patch

from app.ai.schemas import AnalysisContext
from app.ai.orchestrator import AIOrchestrator
from app.ai.providers.base import BaseLLMProvider

class MockProvider(BaseLLMProvider):
    async def generate(self, *args, **kwargs):
        return {
            "content": json.dumps({
                "decision": "Hire",
                "score": 8.5,
                "confidence": 0.9,
                "explanation": "Mocked explanation",
                "evidence": ["Evidence 1"],
                "recommendations": ["Recommendation 1"]
            }),
            "metadata": {}
        }
    
    async def generate_stream(self, *args, **kwargs):
        yield ""

@pytest.fixture
def mock_context():
    return AnalysisContext(
        candidate_id="c123",
        job_id="j456",
        candidate_text="Experienced Python Developer...",
        job_text="Looking for a Python Developer..."
    )

@pytest.mark.asyncio
@patch("app.ai.agents.base.ModelRouter.get_provider")
async def test_ai_orchestrator_sync(mock_get_provider, mock_context):
    mock_get_provider.return_value = MockProvider()
    
    orchestrator = AIOrchestrator()
    result = await orchestrator.analyze_candidate_sync(mock_context)
    
    assert result["candidate_id"] == "c123"
    assert result["job_id"] == "j456"
    assert "resume" in result["reports"]
    assert "skill_gap" in result["reports"]
    assert "interview" in result["reports"]
    assert "hiring_risk" in result["reports"]
    assert "company_fit" in result["reports"]
    
    assert result["decision"]["decision"] == "Hire"
    assert result["decision"]["score"] == 8.5
    assert result["decision"]["explanation"] == "Mocked explanation"
