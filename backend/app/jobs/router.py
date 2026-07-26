"""
Job Description API Router

Endpoints for job CRUD, hiring team management,
applications, and JD file upload with AI extraction.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import UserRole, get_current_user, require_permission, require_roles
from app.database import get_db
from app.jobs.models import ApplicationStatus, JobStatus, WorkMode
from app.jobs.schemas import (
    AddHiringTeamRequest,
    ApplicationResponse,
    ApplyToJobRequest,
    CreateJobRequest,
    HiringTeamMemberResponse,
    JobListResponse,
    JobResponse,
    JobStatsResponse,
    JobSummaryResponse,
    UpdateApplicationStatusRequest,
    UpdateJobRequest,
)
from app.jobs.service import JobService

router = APIRouter(prefix="/jobs", tags=["Job Descriptions"])


# ─── Job CRUD ──────────────────────────────────────────

@router.post(
    "/",
    response_model=JobResponse,
    status_code=201,
    summary="Create job description",
    description="Create a new job opening. AI automatically extracts skills and generates embeddings.",
)
async def create_job(
    body: CreateJobRequest,
    user=Depends(require_permission("manage_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    job = await service.create_job(
        created_by=user.id,
        **body.model_dump(),
    )
    return JobResponse.model_validate(job)


@router.get(
    "/",
    response_model=JobListResponse,
    summary="List jobs",
    description="List all jobs with filtering by status, department, work mode, and search.",
)
async def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[JobStatus] = Query(None),
    department: Optional[str] = Query(None),
    work_mode: Optional[WorkMode] = Query(None),
    search: Optional[str] = Query(None, max_length=200),
    user=Depends(require_permission("view_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    result = await service.list_jobs(
        page=page,
        page_size=page_size,
        status=status,
        department=department,
        work_mode=work_mode,
        search=search,
    )
    return JobListResponse(
        jobs=[
            JobSummaryResponse(
                **{k: v for k, v in JobResponse.model_validate(item["job"]).model_dump().items()
                   if k in JobSummaryResponse.model_fields},
                application_count=item["application_count"],
            )
            for item in result["jobs"]
        ],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@router.get(
    "/{job_id}",
    response_model=JobResponse,
    summary="Get job details",
)
async def get_job(
    job_id: UUID,
    user=Depends(require_permission("view_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    job = await service.get_job(job_id)
    return JobResponse.model_validate(job)


@router.patch(
    "/{job_id}",
    response_model=JobResponse,
    summary="Update job description",
)
async def update_job(
    job_id: UUID,
    body: UpdateJobRequest,
    user=Depends(require_permission("manage_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    update_data = body.model_dump(exclude_unset=True)
    job = await service.update_job(job_id, **update_data)
    return JobResponse.model_validate(job)


@router.delete(
    "/{job_id}",
    status_code=204,
    summary="Archive job",
)
async def delete_job(
    job_id: UUID,
    user=Depends(require_permission("manage_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    await service.delete_job(job_id)


# ─── JD File Upload ────────────────────────────────────

@router.post(
    "/{job_id}/upload-jd",
    response_model=JobResponse,
    summary="Upload JD file (PDF)",
    description="Upload a PDF job description file. AI extracts text and processes it.",
)
async def upload_jd_file(
    job_id: UUID,
    file: UploadFile = File(...),
    user=Depends(require_permission("manage_jobs")),
    db: AsyncSession = Depends(get_db),
):
    from app.core.storage import storage_service
    from app.ai.parser import extract_text_from_pdf

    # Store file
    file_path = await storage_service.upload_file(
        file,
        directory="jd_files",
        prefix="jd",
        allowed_extensions=[".pdf"],
    )

    # Extract text from PDF
    file_bytes = await storage_service.read_file(file_path)
    extracted_text = await extract_text_from_pdf(file_bytes)

    # Update job with extracted text
    service = JobService(db)
    job = await service.update_job(
        job_id,
        description=extracted_text,
        jd_file_path=file_path,
    )
    return JobResponse.model_validate(job)


# ─── Hiring Team ───────────────────────────────────────

@router.post(
    "/{job_id}/team",
    response_model=HiringTeamMemberResponse,
    status_code=201,
    summary="Add hiring team member",
)
async def add_team_member(
    job_id: UUID,
    body: AddHiringTeamRequest,
    user=Depends(require_permission("manage_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    member = await service.add_team_member(
        job_id=job_id,
        user_id=body.user_id,
        role_in_hiring=body.role_in_hiring,
    )
    return HiringTeamMemberResponse.model_validate(member)


@router.delete(
    "/{job_id}/team/{user_id}",
    status_code=204,
    summary="Remove hiring team member",
)
async def remove_team_member(
    job_id: UUID,
    user_id: UUID,
    current_user=Depends(require_permission("manage_jobs")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    await service.remove_team_member(job_id, user_id)


# ─── Applications ─────────────────────────────────────

@router.post(
    "/{job_id}/apply",
    response_model=ApplicationResponse,
    status_code=201,
    summary="Apply to job",
    description="Submit a candidate's application to a job opening.",
)
async def apply_to_job(
    job_id: UUID,
    body: ApplyToJobRequest,
    user=Depends(require_permission("upload_resume")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    application = await service.apply_to_job(job_id, body.candidate_id)
    return ApplicationResponse.model_validate(application)


@router.get(
    "/{job_id}/applications",
    response_model=list[ApplicationResponse],
    summary="List applications for a job",
)
async def list_applications(
    job_id: UUID,
    status: Optional[ApplicationStatus] = Query(None),
    user=Depends(require_permission("view_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    applications = await service.get_job_applications(job_id, status)
    return [ApplicationResponse.model_validate(a) for a in applications]


@router.patch(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    summary="Update application status",
)
async def update_application(
    application_id: UUID,
    body: UpdateApplicationStatusRequest,
    user=Depends(require_permission("manage_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    application = await service.update_application_status(
        application_id=application_id,
        status=body.status,
        recruiter_notes=body.recruiter_notes,
        rejection_reason=body.rejection_reason,
    )
    return ApplicationResponse.model_validate(application)


# ─── Statistics ────────────────────────────────────────

@router.get(
    "/stats/overview",
    response_model=JobStatsResponse,
    summary="Job statistics",
    description="Get aggregate job and application statistics for the dashboard.",
)
async def job_stats(
    user=Depends(require_permission("view_analytics")),
    db: AsyncSession = Depends(get_db),
):
    service = JobService(db)
    stats = await service.get_job_stats()
    return JobStatsResponse(**stats)
