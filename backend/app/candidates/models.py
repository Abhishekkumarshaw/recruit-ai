"""
Candidate Database Models

Stores candidate profiles with parsed resume data, embeddings,
and links to their applications.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from app.database import Base


class Candidate(Base):
    """
    Candidate profile with parsed resume data.

    The parsed_data field stores the complete structured extraction
    as JSON. Individual fields are also stored in dedicated columns
    for efficient querying and filtering.
    """
    __tablename__ = "candidates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    # (Resume file details have been moved to the Resume model)

    # Parsed personal info
    name = Column(String(255), nullable=True, index=True)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(30), nullable=True)
    location = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)

    # Structured data (JSON columns for complex nested data)
    skills = Column(JSON, nullable=False, default=list)          # ["Python", "React", ...]
    experience = Column(JSON, nullable=False, default=list)       # [{company, title, duration, ...}]
    education = Column(JSON, nullable=False, default=list)        # [{institution, degree, field, ...}]
    projects = Column(JSON, nullable=False, default=list)         # [{name, description, technologies, ...}]
    certifications = Column(JSON, nullable=False, default=list)   # [{name, issuer, year}]
    achievements = Column(JSON, nullable=False, default=list)     # ["Achievement 1", ...]
    languages = Column(JSON, nullable=False, default=list)        # ["English", "Spanish"]

    # Links
    github_url = Column(String(500), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    portfolio_url = Column(String(500), nullable=True)

    # Computed metrics
    total_experience_years = Column(Float, nullable=True)
    skill_count = Column(Integer, nullable=True)

    # Complete parsed data as JSON (backup of all extracted data)
    parsed_data = Column(JSON, nullable=True)

    # Sentence embedding for semantic matching
    embedding = Column(Vector(384), nullable=True)

    # Status
    is_parsed = Column(Boolean, default=False, nullable=False)
    parsing_error = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    applications = relationship("JobApplication", back_populates="candidate", cascade="all, delete-orphan")
    resumes = relationship("Resume", back_populates="candidate", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_candidates_skills", "skills", postgresql_using="gin"),
    )

    def __repr__(self) -> str:
        return f"<Candidate {self.name or 'Unknown'} ({self.email})>"


class Resume(Base):
    """
    Represents an uploaded resume document for a candidate.
    """
    __tablename__ = "resumes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id = Column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    file_path = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(10), nullable=False)  # "pdf", "docx"
    
    # Resume text (full extracted text for search/matching)
    resume_text = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    
    candidate = relationship("Candidate", back_populates="resumes")

    def __repr__(self) -> str:
        return f"<Resume {self.file_name} for Candidate {self.candidate_id}>"

