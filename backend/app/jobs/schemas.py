"""
Job Description Pydantic Schemas

Request/response models for job CRUD, applications, and AI extraction.
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.jobs.models import ApplicationStatus, JobStatus, WorkMode


# ─── Request Schemas ────────────────────────────────────

class CreateJobRequest(BaseModel):
    """Create a new job description."""
    title: str = Field(..., min_length=3, max_length=255)
    department: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, max_length=255)
    description: str = Field(..., min_length=50)
    responsibilities: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    tools_technologies: List[str] = Field(default_factory=list)
    experience_min: Optional[int] = Field(None, ge=0, le=50)
    experience_max: Optional[int] = Field(None, ge=0, le=50)
    education_level: Optional[str] = None
    certifications_required: List[str] = Field(default_factory=list)
    salary_min: Optional[float] = Field(None, ge=0)
    salary_max: Optional[float] = Field(None, ge=0)
    salary_currency: str = "USD"
    work_mode: WorkMode = WorkMode.ONSITE
    employment_type: str = "full_time"
    closes_at: Optional[datetime] = None


class UpdateJobRequest(BaseModel):
    """Update an existing job description."""
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    department: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, min_length=50)
    responsibilities: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    tools_technologies: Optional[List[str]] = None
    experience_min: Optional[int] = Field(None, ge=0, le=50)
    experience_max: Optional[int] = Field(None, ge=0, le=50)
    education_level: Optional[str] = None
    certifications_required: Optional[List[str]] = None
    salary_min: Optional[float] = Field(None, ge=0)
    salary_max: Optional[float] = Field(None, ge=0)
    salary_currency: Optional[str] = None
    work_mode: Optional[WorkMode] = None
    employment_type: Optional[str] = None
    status: Optional[JobStatus] = None
    closes_at: Optional[datetime] = None


class AddHiringTeamRequest(BaseModel):
    """Add a member to the hiring team."""
    user_id: UUID
    role_in_hiring: str = "reviewer"  # "lead", "reviewer", "interviewer"


class UpdateApplicationStatusRequest(BaseModel):
    """Update a job application's status."""
    status: ApplicationStatus
    recruiter_notes: Optional[str] = None
    rejection_reason: Optional[str] = None


class ApplyToJobRequest(BaseModel):
    """Candidate applies to a job."""
    candidate_id: UUID


# ─── Response Schemas ───────────────────────────────────

class HiringTeamMemberResponse(BaseModel):
    id: UUID
    user_id: UUID
    role_in_hiring: str
    added_at: datetime

    model_config = {"from_attributes": True}


class JobResponse(BaseModel):
    """Full job description response."""
    id: UUID
    title: str
    department: Optional[str] = None
    location: Optional[str] = None
    description: str
    responsibilities: Optional[str] = None
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    tools_technologies: List[str] = []
    experience_min: Optional[int] = None
    experience_max: Optional[int] = None
    education_level: Optional[str] = None
    certifications_required: List[str] = []
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    work_mode: WorkMode
    employment_type: str
    status: JobStatus
    ai_extracted_skills: Optional[dict] = None
    ai_extracted_responsibilities: Optional[list] = None
    ai_extracted_qualifications: Optional[list] = None
    jd_file_path: Optional[str] = None
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    closes_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class JobSummaryResponse(BaseModel):
    """Compact job listing response."""
    id: UUID
    title: str
    department: Optional[str] = None
    location: Optional[str] = None
    work_mode: WorkMode
    status: JobStatus
    required_skills: List[str] = []
    experience_min: Optional[int] = None
    experience_max: Optional[int] = None
    application_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class JobListResponse(BaseModel):
    """Paginated job list."""
    jobs: List[JobSummaryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ApplicationResponse(BaseModel):
    """Job application response."""
    id: UUID
    job_id: UUID
    candidate_id: UUID
    status: ApplicationStatus
    match_score: Optional[float] = None
    recruiter_notes: Optional[str] = None
    rejection_reason: Optional[str] = None
    applied_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class JobStatsResponse(BaseModel):
    """Job statistics for dashboard."""
    total_jobs: int
    active_jobs: int
    total_applications: int
    avg_applications_per_job: float
    jobs_by_department: dict
    jobs_by_status: dict
