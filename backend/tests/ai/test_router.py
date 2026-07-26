import pytest
import json
from fastapi import FastAPI
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.ai.router import router
from app.ai.schemas import AgentResponse
from app.ai.providers.base import BaseLLMProvider

app = FastAPI()
app.include_router(router)
client = TestClient(app)

class MockProvider(BaseLLMProvider):
    async def generate(self, *args, **kwargs):
        return {
            "content": json.dumps({
                "decision": "Hire",
                "score": 9.0,
                "confidence": 0.95,
                "explanation": "API Mocked explanation",
                "evidence": ["Evidence 1"],
                "recommendations": ["Recommendation 1"]
            }),
            "metadata": {}
        }
    
    async def generate_stream(self, *args, **kwargs):
        yield ""

@pytest.fixture(autouse=True)
def mock_get_provider():
    with patch("app.ai.agents.base.ModelRouter.get_provider") as mock:
        mock.return_value = MockProvider()
        yield mock

def test_analyze_resume():
    response = client.post(
        "/api/v1/ai/resume-analysis",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 9.0
    assert data["explanation"] == "API Mocked explanation"

def test_analyze_skill_gap():
    response = client.post(
        "/api/v1/ai/skill-gap",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    assert response.json()["score"] == 9.0

def test_generate_interview_questions():
    response = client.post(
        "/api/v1/ai/interview-questions",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    assert response.json()["score"] == 9.0

def test_analyze_hiring_risk():
    response = client.post(
        "/api/v1/ai/hiring-risk",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    assert response.json()["score"] == 9.0

def test_analyze_company_fit():
    response = client.post(
        "/api/v1/ai/company-fit",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    assert response.json()["score"] == 9.0

def test_generate_hiring_decision():
    response = client.post(
        "/api/v1/ai/hiring-decision",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    assert response.json()["score"] == 9.0

def test_run_full_analysis():
    response = client.post(
        "/api/v1/ai/analyze-all",
        json={
            "candidate_id": "1",
            "job_id": "1",
            "candidate_text": "text",
            "job_text": "text"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "reports" in data
    assert "resume" in data["reports"]
    assert "decision" in data
    assert data["decision"]["score"] == 9.0

def test_validation_error():
    response = client.post(
        "/api/v1/ai/resume-analysis",
        json={"missing": "fields"}
    )
    assert response.status_code == 422
