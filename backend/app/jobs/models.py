"""
Job Description Database Models

Defines Job, JobApplication, and HiringTeamMember tables.
"""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSON, UUID
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from app.database import Base
from app.ai.models import AIAnalysis


class JobStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"
    ARCHIVED = "archived"


class WorkMode(str, enum.Enum):
    REMOTE = "remote"
    ONSITE = "onsite"
    HYBRID = "hybrid"


class ApplicationStatus(str, enum.Enum):
    APPLIED = "applied"
    SCREENING = "screening"
    SHORTLISTED = "shortlisted"
    INTERVIEW = "interview"
    ASSESSMENT = "assessment"
    OFFERED = "offered"
    HIRED = "hired"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class InterviewStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELED = "canceled"
    NO_SHOW = "no_show"


class Job(Base):
    """
    Job Description / Opening.

    Stores both the human-entered fields and AI-extracted metadata.
    The embedding field stores the sentence-transformer vector for
    semantic matching against candidate resumes.
    """
    __tablename__ = "jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    title = Column(String(255), nullable=False, index=True)
    department = Column(String(100), nullable=True, index=True)
    location = Column(String(255), nullable=True)
    description = Column(Text, nullable=False)
    responsibilities = Column(Text, nullable=True)

    # Skills
    required_skills = Column(JSON, nullable=False, default=list)  # ["Python", "FastAPI"]
    preferred_skills = Column(JSON, nullable=False, default=list)
    tools_technologies = Column(JSON, nullable=False, default=list)

    # Experience & Education
    experience_min = Column(Integer, nullable=True)  # years
    experience_max = Column(Integer, nullable=True)
    education_level = Column(String(100), nullable=True)  # "Bachelor's", "Master's"
    certifications_required = Column(JSON, nullable=False, default=list)

    # Compensation
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_currency = Column(String(10), default="USD")

    # Work details
    work_mode = Column(
        Enum(WorkMode, name="work_mode", create_constraint=True),
        default=WorkMode.ONSITE,
    )
    employment_type = Column(String(50), default="full_time")  # full_time, part_time, contract

    # Status
    status = Column(
        Enum(JobStatus, name="job_status", create_constraint=True),
        default=JobStatus.DRAFT,
        nullable=False,
        index=True,
    )

    # AI-extracted data from JD text
    ai_extracted_skills = Column(JSON, nullable=True)
    ai_extracted_responsibilities = Column(JSON, nullable=True)
    ai_extracted_qualifications = Column(JSON, nullable=True)

    # AI-generated embedding for semantic matching
    embedding = Column(Vector(384), nullable=True)

    # JD file
    jd_file_path = Column(String(500), nullable=True)

    # Metadata
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    closes_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    applications = relationship("JobApplication", back_populates="job", cascade="all, delete-orphan")
    hiring_team = relationship("HiringTeamMember", back_populates="job", cascade="all, delete-orphan")
    creator = relationship("User", foreign_keys=[created_by])

    __table_args__ = (
        Index("ix_jobs_department_status", "department", "status"),
    )

    def __repr__(self) -> str:
        return f"<Job {self.title} [{self.status}]>"


class HiringTeamMember(Base):
    """Maps users to jobs as hiring team members."""
    __tablename__ = "hiring_team_members"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id = Column(UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role_in_hiring = Column(String(50), default="reviewer")  # "lead", "reviewer", "interviewer"
    added_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    job = relationship("Job", back_populates="hiring_team")
    user = relationship("User")

    __table_args__ = (
        Index("ix_hiring_team_job_user", "job_id", "user_id", unique=True),
    )


class JobApplication(Base):
    """
    Tracks a candidate's application to a specific job.

    Links candidates to jobs and stores the application status
    through the hiring pipeline, along with the AI match score.
    """
    __tablename__ = "job_applications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id = Column(UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False)

    status = Column(
        Enum(ApplicationStatus, name="application_status", create_constraint=True),
        default=ApplicationStatus.APPLIED,
        nullable=False,
    )
    match_score = Column(Float, nullable=True)  # 0-100

    # Notes
    recruiter_notes = Column(Text, nullable=True)
    rejection_reason = Column(String(500), nullable=True)

    # Timestamps
    applied_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    job = relationship("Job", back_populates="applications")
    candidate = relationship("Candidate", back_populates="applications")
    ai_analysis = relationship("AIAnalysis", back_populates="application", uselist=False, cascade="all, delete-orphan")
    interviews = relationship("Interview", back_populates="application", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_applications_job_candidate", "job_id", "candidate_id", unique=True),
        Index("ix_applications_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<JobApplication job={self.job_id} candidate={self.candidate_id} [{self.status}]>"


class Interview(Base):
    """
    Tracks interviews for a job application.
    """
    __tablename__ = "interviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("job_applications.id", ondelete="CASCADE"), 
        nullable=False, 
        index=True
    )
    
    status = Column(
        Enum(InterviewStatus, name="interview_status", create_constraint=True), 
        default=InterviewStatus.SCHEDULED,
        nullable=False,
        index=True
    )
    scheduled_at = Column(DateTime(timezone=True), nullable=False)
    duration_minutes = Column(Integer, default=60)
    meeting_link = Column(String(500), nullable=True)
    feedback = Column(Text, nullable=True)
    score = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    
    application = relationship("JobApplication", back_populates="interviews")

    def __repr__(self) -> str:
        return f"<Interview {self.id} [{self.status}]>"

