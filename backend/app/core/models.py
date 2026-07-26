"""
Core Domain Models

Includes Organization (Tenant) for multi-tenancy support.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base

class Organization(Base):
    """
    Organization/Tenant model for multi-tenancy.
    All resources (Users, Candidates, Jobs) belong to an Organization.
    """
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    domain = Column(String(255), unique=True, nullable=True)
    
    # White-label branding
    logo_url = Column(String(500), nullable=True)
    primary_color = Column(String(20), default="#000000")
    
    # Billing & Limits
    subscription_tier = Column(String(50), default="free")
    is_active = Column(Boolean, default=True)
    ai_token_quota = Column(String(255), nullable=True) # JSON or string for limits
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Users belonging to this org
    users = relationship("User", back_populates="organization", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Organization {self.name} ({self.slug})>"
