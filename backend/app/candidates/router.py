"""
Candidate API Router

Endpoints for resume upload, candidate CRUD, and statistics.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.candidates.schemas import (
    CandidateListResponse,
    CandidateResponse,
    CandidateStatsResponse,
    CandidateSummaryResponse,
    CreateCandidateRequest,
    ResumeParseResponse,
    UpdateCandidateRequest,
)
from app.candidates.service import CandidateService
from app.core.permissions import UserRole, get_current_user, require_permission
from app.database import get_db

router = APIRouter(prefix="/candidates", tags=["Candidates"])


# ─── Resume Upload ─────────────────────────────────────

@router.post(
    "/upload-resume",
    response_model=ResumeParseResponse,
    status_code=201,
    summary="Upload and parse resume",
    description=(
        "Upload a resume file (PDF or DOCX). The system will:\n"
        "1. Store the file securely\n"
        "2. Extract text from the document\n"
        "3. Run NLP pipeline to extract structured data (name, skills, experience, etc.)\n"
        "4. Generate a sentence embedding for semantic matching\n"
        "5. Create a candidate profile with all extracted data"
    ),
)
async def upload_resume(
    file: UploadFile = File(..., description="Resume file (PDF or DOCX)"),
    job_id: Optional[UUID] = Query(None, description="Optional Job ID to automatically apply and trigger AI Orchestrator"),
    user=Depends(require_permission("upload_resume")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    result = await service.upload_and_parse_resume(
        file=file,
        user_id=user.id if user.role == UserRole.CANDIDATE else None,
        job_id=job_id,
    )
    return ResumeParseResponse(
        candidate=CandidateResponse.model_validate(result["candidate"]),
        parsing_details=result["parsing_details"],
    )


# ─── CRUD ──────────────────────────────────────────────

@router.post(
    "/",
    response_model=CandidateResponse,
    status_code=201,
    summary="Create candidate manually",
    description="Create a candidate profile without a resume upload.",
)
async def create_candidate(
    body: CreateCandidateRequest,
    user=Depends(require_permission("manage_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    candidate = await service.create_candidate(**body.model_dump())
    return CandidateResponse.model_validate(candidate)


@router.get(
    "/",
    response_model=CandidateListResponse,
    summary="List candidates",
    description="List candidates with search, skill filter, and experience filter.",
)
async def list_candidates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, max_length=200),
    skills: Optional[str] = Query(None, description="Comma-separated skills to filter by"),
    min_experience: Optional[float] = Query(None, ge=0),
    is_parsed: Optional[bool] = Query(None),
    user=Depends(require_permission("view_candidates")),
    db: AsyncSession = Depends(get_db),
):
    skills_list = [s.strip() for s in skills.split(",")] if skills else None

    service = CandidateService(db)
    result = await service.list_candidates(
        page=page,
        page_size=page_size,
        search=search,
        skills=skills_list,
        min_experience=min_experience,
        is_parsed=is_parsed,
    )
    return CandidateListResponse(
        candidates=[CandidateSummaryResponse.model_validate(c) for c in result["candidates"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )

@router.get(
    "/search/semantic",
    response_model=List[CandidateSummaryResponse],
    summary="Semantic Search",
    description="Search for candidates using natural language.",
)
async def semantic_search(
    query: str = Query(..., description="Natural language search query"),
    limit: int = Query(10, ge=1, le=50),
    user=Depends(require_permission("view_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    candidates = await service.semantic_search(query=query, limit=limit)
    return [CandidateSummaryResponse.model_validate(c) for c in candidates]


@router.get(
    "/{candidate_id}",
    response_model=CandidateResponse,
    summary="Get candidate details",
)
async def get_candidate(
    candidate_id: UUID,
    user=Depends(require_permission("view_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    candidate = await service.get_candidate(candidate_id)
    return CandidateResponse.model_validate(candidate)


@router.patch(
    "/{candidate_id}",
    response_model=CandidateResponse,
    summary="Update candidate",
)
async def update_candidate(
    candidate_id: UUID,
    body: UpdateCandidateRequest,
    user=Depends(require_permission("manage_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    candidate = await service.update_candidate(
        candidate_id, **body.model_dump(exclude_unset=True)
    )
    return CandidateResponse.model_validate(candidate)


@router.delete(
    "/{candidate_id}",
    status_code=204,
    summary="Delete candidate",
)
async def delete_candidate(
    candidate_id: UUID,
    user=Depends(require_permission("manage_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    await service.delete_candidate(candidate_id)


# ─── Re-parse ──────────────────────────────────────────

@router.post(
    "/{candidate_id}/re-parse",
    response_model=CandidateResponse,
    summary="Re-parse candidate resume",
    description="Re-run the NLP parsing pipeline on an existing candidate's resume.",
)
async def reparse_resume(
    candidate_id: UUID,
    user=Depends(require_permission("manage_candidates")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    candidate = await service.get_candidate(candidate_id)

    if not candidate.resume_file_path:
        from app.core.exceptions import ValidationException
        raise ValidationException("No resume file found for this candidate")

    parsing_details = await service._parse_resume(
        candidate,
        candidate.resume_file_path,
        candidate.resume_file_type or "pdf",
    )
    return CandidateResponse.model_validate(candidate)


# ─── Statistics ────────────────────────────────────────

@router.get(
    "/stats/overview",
    response_model=CandidateStatsResponse,
    summary="Candidate statistics",
    description="Get aggregate candidate statistics for the dashboard.",
)
async def candidate_stats(
    user=Depends(require_permission("view_analytics")),
    db: AsyncSession = Depends(get_db),
):
    service = CandidateService(db)
    stats = await service.get_candidate_stats()
    return CandidateStatsResponse(**stats)
