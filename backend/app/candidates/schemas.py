"""
Candidate Pydantic Schemas

Request/response models for candidate management and resume operations.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# ─── Nested Data Schemas ────────────────────────────────

class ExperienceEntry(BaseModel):
    company: Optional[str] = None
    title: Optional[str] = None
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    duration_months: Optional[int] = None
    description: Optional[str] = None
    technologies: List[str] = []


class EducationEntry(BaseModel):
    institution: Optional[str] = None
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    gpa: Optional[str] = None


class ProjectEntry(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    technologies: List[str] = []
    url: Optional[str] = None


class CertificationEntry(BaseModel):
    name: Optional[str] = None
    issuer: Optional[str] = None
    year: Optional[int] = None
    credential_id: Optional[str] = None


# ─── Request Schemas ────────────────────────────────────

class CreateCandidateRequest(BaseModel):
    """Manually create a candidate profile."""
    name: str = Field(..., min_length=2, max_length=255)
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=30)
    location: Optional[str] = Field(None, max_length=255)
    summary: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    experience: List[ExperienceEntry] = Field(default_factory=list)
    education: List[EducationEntry] = Field(default_factory=list)
    projects: List[ProjectEntry] = Field(default_factory=list)
    certifications: List[CertificationEntry] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    languages: List[str] = Field(default_factory=list)
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None


class UpdateCandidateRequest(BaseModel):
    """Update candidate profile fields."""
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    skills: Optional[List[str]] = None
    experience: Optional[List[ExperienceEntry]] = None
    education: Optional[List[EducationEntry]] = None
    projects: Optional[List[ProjectEntry]] = None
    certifications: Optional[List[CertificationEntry]] = None
    achievements: Optional[List[str]] = None
    languages: Optional[List[str]] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None


# ─── Response Schemas ───────────────────────────────────

class CandidateResponse(BaseModel):
    """Full candidate profile response."""
    id: UUID
    user_id: Optional[UUID] = None
    resume_file_name: Optional[str] = None
    resume_file_type: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = []
    experience: List[dict] = []
    education: List[dict] = []
    projects: List[dict] = []
    certifications: List[dict] = []
    achievements: List[str] = []
    languages: List[str] = []
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    total_experience_years: Optional[float] = None
    skill_count: Optional[int] = None
    is_parsed: bool = False
    parsing_error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CandidateSummaryResponse(BaseModel):
    """Compact candidate listing response."""
    id: UUID
    name: Optional[str] = None
    email: Optional[str] = None
    skills: List[str] = []
    total_experience_years: Optional[float] = None
    education: List[dict] = []
    is_parsed: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class CandidateListResponse(BaseModel):
    """Paginated candidate list."""
    candidates: List[CandidateSummaryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ResumeParseResponse(BaseModel):
    """Response after resume upload and parsing."""
    candidate: CandidateResponse
    parsing_details: Dict[str, Any] = {}
    message: str = "Resume parsed successfully"


class CandidateStatsResponse(BaseModel):
    """Candidate statistics for dashboard."""
    total_candidates: int
    parsed_candidates: int
    top_skills: List[dict]  # [{skill, count}]
    avg_experience_years: float
    education_distribution: dict
