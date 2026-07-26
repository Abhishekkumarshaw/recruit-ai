import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

# Since we don't have a real postgres container with pgvector running during these tests,
# we should mock the repository calls to simulate semantic search and the upload process.
from unittest.mock import AsyncMock, patch

@pytest.fixture
def mock_candidate_service():
    with patch("app.candidates.router.CandidateService") as MockService:
        service_instance = AsyncMock()
        MockService.return_value = service_instance
        yield service_instance

def test_semantic_search_endpoint(mock_candidate_service):
    # Mock get_current_user_id and get_db to bypass DB checks
    from app.core.security import get_current_user_id
    from app.database import get_db
    from app.auth.models import User
    
    app.dependency_overrides[get_current_user_id] = lambda: str(uuid4())
    
    async def override_get_db():
        from unittest.mock import AsyncMock, MagicMock
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_user = User(id=uuid4(), email="test@test.com", role="super_admin", is_active=True)
        mock_result.scalar_one_or_none.return_value = mock_user
        mock_db.execute.return_value = mock_result
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    
    client = TestClient(app)
    
    # Mock the return of semantic search
    from unittest.mock import MagicMock
    mock_candidate = MagicMock()
    mock_candidate.id = uuid4()
    mock_candidate.user_id = None
    mock_candidate.organization_id = None
    mock_candidate.name = "John Doe"
    mock_candidate.email = "john@example.com"
    mock_candidate.phone = None
    mock_candidate.location = None
    mock_candidate.summary = None
    mock_candidate.skills = ["Python", "FastAPI"]
    mock_candidate.experience = []
    mock_candidate.education = []
    mock_candidate.projects = []
    mock_candidate.certifications = []
    mock_candidate.achievements = []
    mock_candidate.languages = []
    mock_candidate.github_url = None
    mock_candidate.linkedin_url = None
    mock_candidate.portfolio_url = None
    mock_candidate.total_experience_years = 5.0
    mock_candidate.skill_count = 2
    mock_candidate.is_parsed = True
    mock_candidate.parsing_error = None
    from datetime import datetime, timezone
    mock_candidate.created_at = datetime.now(timezone.utc)
    mock_candidate.updated_at = datetime.now(timezone.utc)
    
    mock_candidate_service.semantic_search.return_value = [mock_candidate]
    
    response = client.get("/api/v1/candidates/search/semantic?query=python developer&limit=5")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "John Doe"
    
    mock_candidate_service.semantic_search.assert_called_once_with(query="python developer", limit=5)

def test_upload_resume_with_job_id(mock_candidate_service):
    from app.core.security import get_current_user_id
    from app.database import get_db
    from app.auth.models import User
    
    app.dependency_overrides[get_current_user_id] = lambda: str(uuid4())
    
    async def override_get_db():
        from unittest.mock import AsyncMock, MagicMock
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_user = User(id=uuid4(), email="test@test.com", role="candidate", is_active=True)
        mock_result.scalar_one_or_none.return_value = mock_user
        mock_db.execute.return_value = mock_result
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    client = TestClient(app)
    
    job_id = uuid4()
    
    # Create mock return data for upload_and_parse_resume
    from unittest.mock import MagicMock
    mock_candidate = MagicMock()
    mock_candidate.id = uuid4()
    mock_candidate.user_id = None
    mock_candidate.organization_id = None
    mock_candidate.name = "Jane Doe"
    mock_candidate.email = "jane@example.com"
    mock_candidate.phone = None
    mock_candidate.location = None
    mock_candidate.summary = None
    mock_candidate.skills = []
    mock_candidate.experience = []
    mock_candidate.education = []
    mock_candidate.projects = []
    mock_candidate.certifications = []
    mock_candidate.achievements = []
    mock_candidate.languages = []
    mock_candidate.github_url = None
    mock_candidate.linkedin_url = None
    mock_candidate.portfolio_url = None
    mock_candidate.total_experience_years = 0.0
    mock_candidate.skill_count = 0
    mock_candidate.is_parsed = True
    mock_candidate.parsing_error = None
    from datetime import datetime, timezone
    mock_candidate.created_at = datetime.now(timezone.utc)
    mock_candidate.updated_at = datetime.now(timezone.utc)
    
    mock_resume = MagicMock()
    mock_resume.id = uuid4()
    mock_resume.file_name = "resume.pdf"
    mock_resume.file_type = "pdf"
    mock_candidate.resume_file_name = "resume.pdf"
    mock_candidate.resume_file_type = "pdf"
    mock_candidate.resumes = [mock_resume]
    
    mock_candidate_service.upload_and_parse_resume.return_value = {
        "candidate": mock_candidate,
        "parsing_details": {"orchestrator_task_id": "job_1234"}
    }
    
    # We must pass a file payload
    files = {'file': ('resume.pdf', b'dummy content', 'application/pdf')}
    response = client.post(f"/api/v1/candidates/upload-resume?job_id={str(job_id)}", files=files)
    
    assert response.status_code == 201
    data = response.json()
    assert data["candidate"]["name"] == "Jane Doe"
    assert data["parsing_details"]["orchestrator_task_id"] == "job_1234"
    
    mock_candidate_service.upload_and_parse_resume.assert_called_once()
