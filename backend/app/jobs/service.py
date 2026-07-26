"""
Job Description Service Layer

Business logic for job CRUD, AI extraction from JD text,
application management, and statistics.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import (
    AlreadyExistsException,
    NotFoundException,
    ValidationException,
)
from app.core.logging import get_logger
from app.jobs.models import (
    ApplicationStatus,
    HiringTeamMember,
    Job,
    JobApplication,
    JobStatus,
    WorkMode,
)

logger = get_logger(__name__)


from app.jobs.repository import JobRepository, ApplicationRepository, InterviewRepository
from app.jobs.models import Job, JobApplication, Interview, JobStatus, WorkMode, HiringTeamMember

class JobService:
    """Handles all job-related business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.job_repo = JobRepository(Job, db)
        self.app_repo = ApplicationRepository(JobApplication, db)
        self.interview_repo = InterviewRepository(Interview, db)

    # ─── CRUD ──────────────────────────────────────────

    async def create_job(
        self,
        created_by: UUID,
        title: str,
        description: str,
        department: Optional[str] = None,
        location: Optional[str] = None,
        responsibilities: Optional[str] = None,
        required_skills: Optional[List[str]] = None,
        preferred_skills: Optional[List[str]] = None,
        tools_technologies: Optional[List[str]] = None,
        experience_min: Optional[int] = None,
        experience_max: Optional[int] = None,
        education_level: Optional[str] = None,
        certifications_required: Optional[List[str]] = None,
        salary_min: Optional[float] = None,
        salary_max: Optional[float] = None,
        salary_currency: str = "USD",
        work_mode: WorkMode = WorkMode.ONSITE,
        employment_type: str = "full_time",
        closes_at=None,
    ) -> Job:
        """
        Create a new job description.

        After creation, triggers AI extraction of skills and responsibilities
        from the description text, and generates a sentence embedding.
        """
        job = await self.job_repo.create(
            obj_in={
                "title": title,
                "description": description,
                "department": department,
                "location": location,
                "responsibilities": responsibilities,
                "required_skills": required_skills or [],
                "preferred_skills": preferred_skills or [],
                "tools_technologies": tools_technologies or [],
                "experience_min": experience_min,
                "experience_max": experience_max,
                "education_level": education_level,
                "certifications_required": certifications_required or [],
                "salary_min": salary_min,
                "salary_max": salary_max,
                "salary_currency": salary_currency,
                "work_mode": work_mode,
                "employment_type": employment_type,
                "status": JobStatus.DRAFT,
                "created_by": created_by,
                "closes_at": closes_at,
            }
        )

        # AI extraction and embedding generation
        await self._extract_ai_data(job)
        await self._generate_embedding(job)

        logger.info("job.created", job_id=str(job.id), title=title)
        return job

    async def get_job(self, job_id: UUID) -> Job:
        """Get a single job by ID with relationships loaded."""
        job = await self.job_repo.get(job_id)
        if not job:
            raise NotFoundException("Job", job_id)
        # Note: relationships like hiring_team can be fetched via selectinload in repo later if needed
        return job

    async def update_job(self, job_id: UUID, **kwargs) -> Job:
        """Update job fields. Re-runs AI extraction if description changes."""
        job = await self.get_job(job_id)
        description_changed = False

        for key, value in kwargs.items():
            if value is not None and hasattr(job, key):
                if key == "description" and value != job.description:
                    description_changed = True
                setattr(job, key, value)

        job = await self.job_repo.update(db_obj=job, obj_in={})

        # Re-extract and re-embed if description changed
        if description_changed:
            await self._extract_ai_data(job)
            await self._generate_embedding(job)

        logger.info("job.updated", job_id=str(job_id))
        return job

    async def delete_job(self, job_id: UUID) -> None:
        """Soft-delete by archiving the job."""
        job = await self.get_job(job_id)
        job.status = JobStatus.ARCHIVED
        await self.job_repo.update(db_obj=job, obj_in={})
        logger.info("job.archived", job_id=str(job_id))

    async def list_jobs(
        self,
        page: int = 1,
        page_size: int = 20,
        status: Optional[JobStatus] = None,
        department: Optional[str] = None,
        work_mode: Optional[WorkMode] = None,
        search: Optional[str] = None,
    ) -> dict:
        """List jobs with pagination and filtering."""
        total = await self.job_repo.count_jobs(status, department, work_mode, search)
        
        offset = (page - 1) * page_size
        jobs = await self.job_repo.list_jobs(
            skip=offset, limit=page_size, status=status, 
            department=department, work_mode=work_mode, search=search
        )

        # Get application counts
        jobs_with_counts = []
        for job in jobs:
            count_result = await self.db.execute(
                select(func.count(JobApplication.id)).where(JobApplication.job_id == job.id)
            )
            app_count = count_result.scalar() or 0
            jobs_with_counts.append({"job": job, "application_count": app_count})

        total_pages = (total + page_size - 1) // page_size

        return {
            "jobs": jobs_with_counts,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    # ─── Hiring Team ───────────────────────────────────

    async def add_team_member(
        self, job_id: UUID, user_id: UUID, role_in_hiring: str = "reviewer"
    ) -> HiringTeamMember:
        """Add a user to the hiring team for a job."""
        # Verify job exists
        await self.get_job(job_id)

        # Check if already a member
        existing = await self.db.execute(
            select(HiringTeamMember).where(
                HiringTeamMember.job_id == job_id,
                HiringTeamMember.user_id == user_id,
            )
        )
        if existing.scalar_one_or_none():
            raise AlreadyExistsException("HiringTeamMember", "user_id", str(user_id))

        member = HiringTeamMember(
            job_id=job_id,
            user_id=user_id,
            role_in_hiring=role_in_hiring,
        )
        self.db.add(member)
        await self.db.flush()
        return member

    async def remove_team_member(self, job_id: UUID, user_id: UUID) -> None:
        """Remove a user from the hiring team."""
        result = await self.db.execute(
            select(HiringTeamMember).where(
                HiringTeamMember.job_id == job_id,
                HiringTeamMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            raise NotFoundException("HiringTeamMember")
        await self.db.delete(member)
        await self.db.flush()

    # ─── Applications ──────────────────────────────────

    async def apply_to_job(self, job_id: UUID, candidate_id: UUID) -> JobApplication:
        """Create a job application for a candidate."""
        job = await self.get_job(job_id)
        if job.status != JobStatus.ACTIVE:
            raise ValidationException("Cannot apply to a job that is not active")

        # Check for existing application
        existing = await self.db.execute(
            select(JobApplication).where(
                JobApplication.job_id == job_id,
                JobApplication.candidate_id == candidate_id,
            )
        )
        if existing.scalar_one_or_none():
            raise AlreadyExistsException("Application", "candidate_id", str(candidate_id))

        application = await self.app_repo.create(
            obj_in={
                "job_id": job_id,
                "candidate_id": candidate_id,
                "status": ApplicationStatus.APPLIED,
            }
        )

        logger.info("application.created", job_id=str(job_id), candidate_id=str(candidate_id))
        return application

    async def update_application_status(
        self,
        application_id: UUID,
        status: ApplicationStatus,
        recruiter_notes: Optional[str] = None,
        rejection_reason: Optional[str] = None,
    ) -> JobApplication:
        """Update a job application's status in the hiring pipeline."""
        result = await self.db.execute(
            select(JobApplication).where(JobApplication.id == application_id)
        )
        application = result.scalar_one_or_none()
        if not application:
            raise NotFoundException("JobApplication", application_id)

        application.status = status
        if recruiter_notes:
            application.recruiter_notes = recruiter_notes
        if rejection_reason:
            application.rejection_reason = rejection_reason

        application = await self.app_repo.update(db_obj=application, obj_in={})

        logger.info(
            "application.status_updated",
            application_id=str(application_id),
            new_status=status.value,
        )
        return application

    async def get_job_applications(
        self, job_id: UUID, status: Optional[ApplicationStatus] = None
    ) -> List[JobApplication]:
        """Get all applications for a job, optionally filtered by status."""
        query = select(JobApplication).where(JobApplication.job_id == job_id)
        if status:
            query = query.where(JobApplication.status == status)
        query = query.order_by(JobApplication.match_score.desc().nullslast())

        result = await self.db.execute(query)
        return list(result.scalars().all())

    # ─── Statistics ────────────────────────────────────

    async def get_job_stats(self) -> dict:
        """Get job statistics for the dashboard."""
        total = await self.db.execute(select(func.count(Job.id)))
        active = await self.db.execute(
            select(func.count(Job.id)).where(Job.status == JobStatus.ACTIVE)
        )
        total_apps = await self.db.execute(select(func.count(JobApplication.id)))

        by_dept = await self.db.execute(
            select(Job.department, func.count(Job.id))
            .where(Job.department.isnot(None))
            .group_by(Job.department)
        )
        by_status = await self.db.execute(
            select(Job.status, func.count(Job.id)).group_by(Job.status)
        )

        total_count = total.scalar() or 0
        total_apps_count = total_apps.scalar() or 0

        return {
            "total_jobs": total_count,
            "active_jobs": active.scalar() or 0,
            "total_applications": total_apps_count,
            "avg_applications_per_job": round(total_apps_count / max(total_count, 1), 1),
            "jobs_by_department": {row[0]: row[1] for row in by_dept.all()},
            "jobs_by_status": {row[0]: row[1] for row in by_status.all()},
        }

    # ─── AI Integration (Internal) ────────────────────

    async def _extract_ai_data(self, job: Job) -> None:
        """
        Use AI/NLP to extract skills, responsibilities, and qualifications
        from the job description text.
        """
        try:
            from app.ai.parser import extract_jd_data
            extracted = await extract_jd_data(job.description)
            job.ai_extracted_skills = extracted.get("skills", [])
            job.ai_extracted_responsibilities = extracted.get("responsibilities", [])
            job.ai_extracted_qualifications = extracted.get("qualifications", [])
            await self.job_repo.update(db_obj=job, obj_in={})
        except Exception as e:
            logger.warning("ai.jd_extraction_failed", error=str(e), job_id=str(job.id))

    async def _generate_embedding(self, job: Job) -> None:
        """Generate sentence embedding for semantic matching."""
        try:
            from app.ai.embeddings import embedding_service
            # Combine key fields for a richer embedding
            text = f"{job.title}. {job.description}"
            if job.responsibilities:
                text += f" {job.responsibilities}"
            text += f" Skills: {', '.join(job.required_skills)}"

            embedding = await embedding_service.encode(text)
            job.embedding = embedding
            await self.job_repo.update(db_obj=job, obj_in={})
        except Exception as e:
            logger.warning("ai.embedding_failed", error=str(e), job_id=str(job.id))
