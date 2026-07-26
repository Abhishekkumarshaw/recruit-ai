"""
Candidate Service Layer

Business logic for candidate management, resume upload/parsing,
and candidate statistics. Delegates parsing to the AI layer.
"""

from collections import Counter
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.candidates.models import Candidate
from app.core.exceptions import NotFoundException, FileProcessingException
from app.core.logging import get_logger
from app.core.storage import storage_service

logger = get_logger(__name__)


from app.candidates.repository import CandidateRepository, ResumeRepository
from app.candidates.models import Candidate, Resume

class CandidateService:
    """Handles all candidate-related business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.candidate_repo = CandidateRepository(Candidate, db)
        self.resume_repo = ResumeRepository(Resume, db)

    # ─── Resume Upload & Parse ─────────────────────────

    async def upload_and_parse_resume(
        self,
        file: UploadFile,
        user_id: Optional[UUID] = None,
        job_id: Optional[UUID] = None,
    ) -> dict:
        """
        Upload a resume file, parse it using NLP, and create a candidate profile.
        If job_id is provided, it automatically creates a JobApplication and triggers the AI Orchestrator.

        Supports PDF and DOCX formats. Uses PyMuPDF for PDF and python-docx
        for DOCX extraction, then runs the NLP pipeline to extract structured data.

        Args:
            file: The uploaded resume file.
            user_id: Optional user ID to link the candidate profile to.

        Returns:
            Dict with candidate profile and parsing details.
        """
        if not file.filename:
            raise FileProcessingException("File must have a filename")

        file_ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        if file_ext not in ("pdf", "docx"):
            raise FileProcessingException(
                f"Unsupported file format: .{file_ext}. Only PDF and DOCX are supported.",
                filename=file.filename,
            )

        # Store the file
        file_path = await storage_service.upload_file(
            file,
            directory="resumes",
            prefix="resume",
            allowed_extensions=[".pdf", ".docx"],
        )

        # Create candidate record
        candidate = await self.candidate_repo.create(
            obj_in={
                "user_id": user_id,
                "is_parsed": False,
            }
        )
        
        # Create resume record
        resume = await self.resume_repo.create(
            obj_in={
                "candidate_id": candidate.id,
                "file_path": file_path,
                "file_name": file.filename,
                "file_type": file_ext,
            }
        )

        # Parse the resume
        parsing_details = await self._parse_resume(candidate, resume, file_ext)

        logger.info(
            "candidate.resume_uploaded",
            candidate_id=str(candidate.id),
            filename=file.filename,
        )

        if job_id:
            # Integrate with AI Orchestrator
            try:
                from app.jobs.repository import ApplicationRepository
                from app.jobs.models import JobApplication, ApplicationStatus
                
                app_repo = ApplicationRepository(JobApplication, self.db)
                
                # Create application if it doesn't exist
                application = await app_repo.get_by_job_and_candidate(job_id, candidate.id)
                if not application:
                    application = await app_repo.create(
                        obj_in={
                            "job_id": job_id,
                            "candidate_id": candidate.id,
                            "status": ApplicationStatus.APPLIED,
                        }
                    )
                
                # Trigger orchestrator
                from app.ai.orchestrator import AIOrchestrator
                from app.ai.schemas import AnalysisContext
                from app.core.redis import get_redis_pool
                
                redis_pool = await get_redis_pool()
                orchestrator = AIOrchestrator()
                context = AnalysisContext(
                    candidate_id=str(candidate.id),
                    job_id=str(job_id),
                    metadata={"source": "resume_upload"}
                )
                
                task_id = await orchestrator.analyze_candidate_async(redis_pool, context)
                parsing_details["orchestrator_task_id"] = task_id
                logger.info("orchestrator.triggered", application_id=str(application.id), task_id=task_id)
            except Exception as e:
                logger.error("orchestrator.trigger_failed", error=str(e))
                parsing_details["orchestrator_error"] = str(e)

        return {
            "candidate": candidate,
            "parsing_details": parsing_details,
        }

    async def _parse_resume(
        self,
        candidate: Candidate,
        resume: Resume,
        file_type: str,
    ) -> Dict[str, Any]:
        """
        Run the NLP parsing pipeline on the resume.

        Extracts text, runs NER, extracts structured data,
        and generates sentence embedding.
        """
        parsing_details = {"steps": []}

        try:
            # Step 1: Extract raw text
            file_bytes = await storage_service.read_file(resume.file_path)

            if file_type == "pdf":
                from app.ai.parser import extract_text_from_pdf
                raw_text = await extract_text_from_pdf(file_bytes)
            else:
                from app.ai.parser import extract_text_from_docx
                raw_text = await extract_text_from_docx(file_bytes)

            resume.resume_text = raw_text
            await self.resume_repo.update(db_obj=resume, obj_in={"resume_text": raw_text})
            parsing_details["steps"].append({"step": "text_extraction", "status": "success", "chars": len(raw_text)})

            # Step 2: NLP extraction
            from app.ai.parser import parse_resume_text
            parsed_data = await parse_resume_text(raw_text)

            # Map parsed data to candidate fields
            candidate.name = parsed_data.get("name")
            candidate.email = parsed_data.get("email")
            candidate.phone = parsed_data.get("phone")
            candidate.location = parsed_data.get("location")
            candidate.summary = parsed_data.get("summary")
            candidate.skills = parsed_data.get("skills", [])
            candidate.experience = parsed_data.get("experience", [])
            candidate.education = parsed_data.get("education", [])
            candidate.projects = parsed_data.get("projects", [])
            candidate.certifications = parsed_data.get("certifications", [])
            candidate.achievements = parsed_data.get("achievements", [])
            candidate.languages = parsed_data.get("languages", [])
            candidate.github_url = parsed_data.get("github_url")
            candidate.linkedin_url = parsed_data.get("linkedin_url")
            candidate.portfolio_url = parsed_data.get("portfolio_url")
            candidate.total_experience_years = parsed_data.get("total_experience_years")
            candidate.skill_count = len(candidate.skills)
            candidate.parsed_data = parsed_data

            parsing_details["steps"].append({
                "step": "nlp_extraction",
                "status": "success",
                "fields_extracted": len([v for v in parsed_data.values() if v]),
            })

            # Step 3: Generate embedding
            try:
                from app.ai.embeddings import embedding_service
                embedding = await embedding_service.encode(raw_text)
                candidate.embedding = embedding
                parsing_details["steps"].append({"step": "embedding", "status": "success"})
            except Exception as e:
                parsing_details["steps"].append({"step": "embedding", "status": "failed", "error": str(e)})

            candidate.is_parsed = True
            candidate.parsing_error = None

        except Exception as e:
            candidate.is_parsed = False
            candidate.parsing_error = str(e)
            parsing_details["steps"].append({"step": "parsing", "status": "failed", "error": str(e)})
            logger.error("candidate.parsing_failed", error=str(e), candidate_id=str(candidate.id))

        await self.candidate_repo.update(
            db_obj=candidate, 
            obj_in={
                c.name: getattr(candidate, c.name) for c in candidate.__table__.columns
            }
        )
        return parsing_details

    # ─── CRUD ──────────────────────────────────────────

    async def create_candidate(
        self,
        user_id: Optional[UUID] = None,
        **kwargs,
    ) -> Candidate:
        """Create a candidate profile manually (without resume upload)."""
        # Serialize nested Pydantic models to dicts
        for field in ["experience", "education", "projects", "certifications"]:
            if field in kwargs and kwargs[field]:
                kwargs[field] = [
                    item.model_dump() if hasattr(item, "model_dump") else item
                    for item in kwargs[field]
                ]

        candidate = await self.candidate_repo.create(
            obj_in={
                "user_id": user_id,
                "skill_count": len(kwargs.get("skills", [])),
                "is_parsed": True,
                **kwargs
            }
        )

        # Generate embedding from available text
        text_parts = [kwargs.get("name", ""), kwargs.get("summary", "")]
        text_parts.extend(kwargs.get("skills", []))
        text = " ".join([p for p in text_parts if p])
        if text.strip():
            try:
                from app.ai.embeddings import embedding_service
                embedding = await embedding_service.encode(text)
                await self.candidate_repo.update(db_obj=candidate, obj_in={"embedding": embedding})
            except Exception as e:
                logger.warning("candidate.embedding_failed", error=str(e))

        logger.info("candidate.created", candidate_id=str(candidate.id))
        return candidate

    async def get_candidate(self, candidate_id: UUID) -> Candidate:
        """Get a candidate by ID."""
        candidate = await self.candidate_repo.get(candidate_id)
        if not candidate:
            raise NotFoundException("Candidate", candidate_id)
        return candidate

    async def update_candidate(self, candidate_id: UUID, **kwargs) -> Candidate:
        """Update candidate profile fields."""
        candidate = await self.get_candidate(candidate_id)

        for key, value in kwargs.items():
            if value is not None and hasattr(candidate, key):
                # Serialize nested Pydantic models
                if key in ["experience", "education", "projects", "certifications"]:
                    value = [
                        item.model_dump() if hasattr(item, "model_dump") else item
                        for item in value
                    ]
                setattr(candidate, key, value)

        if "skills" in kwargs and kwargs["skills"] is not None:
            candidate.skill_count = len(kwargs["skills"])

        candidate = await self.candidate_repo.update(db_obj=candidate, obj_in={})
        logger.info("candidate.updated", candidate_id=str(candidate_id))
        return candidate

    async def delete_candidate(self, candidate_id: UUID) -> None:
        """Delete a candidate and their resume files."""
        candidate = await self.get_candidate(candidate_id)

        # Delete resume files
        resumes = await self.resume_repo.get_by_candidate(candidate_id)
        for r in resumes:
            try:
                await storage_service.delete_file(r.file_path)
            except Exception as e:
                logger.warning("candidate.file_delete_failed", error=str(e))

        await self.candidate_repo.remove(id=candidate_id)
        logger.info("candidate.deleted", candidate_id=str(candidate_id))

    async def list_candidates(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        skills: Optional[List[str]] = None,
        min_experience: Optional[float] = None,
        is_parsed: Optional[bool] = None,
    ) -> dict:
        """List candidates with pagination and filtering."""
        offset = (page - 1) * page_size
        candidates, total = await self.candidate_repo.list_with_filters(
            skip=offset,
            limit=page_size,
            search=search,
            skills=skills,
            min_experience=min_experience,
            is_parsed=is_parsed
        )

        # If skill filter, apply in-memory (JSON column filtering)
        if skills:
            candidates = [
                c for c in candidates
                if c.skills and any(
                    skill.lower() in [s.lower() for s in (c.skills or [])]
                    for skill in skills
                )
            ]

        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 1

        return {
            "candidates": candidates,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    async def semantic_search(self, query: str, limit: int = 10) -> List[Candidate]:
        """
        Perform a semantic search for candidates based on a natural language query.
        """
        try:
            from app.ai.embeddings import embedding_service
            query_embedding = await embedding_service.encode(query)
            candidates = await self.candidate_repo.semantic_search(query_embedding, limit)
            return candidates
        except Exception as e:
            logger.error("candidate.semantic_search_failed", error=str(e))
            return []

    # ─── Statistics ────────────────────────────────────

    async def get_candidate_stats(self) -> dict:
        """Get candidate statistics for the dashboard."""
        total = await self.db.execute(select(func.count(Candidate.id)))
        parsed = await self.db.execute(
            select(func.count(Candidate.id)).where(Candidate.is_parsed == True)
        )
        avg_exp = await self.db.execute(
            select(func.avg(Candidate.total_experience_years))
            .where(Candidate.total_experience_years.isnot(None))
        )

        # Get all skills for aggregation
        all_candidates = await self.db.execute(
            select(Candidate.skills).where(Candidate.skills.isnot(None))
        )
        skill_counter = Counter()
        for row in all_candidates.all():
            if row[0]:
                for skill in row[0]:
                    skill_counter[skill] += 1

        top_skills = [
            {"skill": skill, "count": count}
            for skill, count in skill_counter.most_common(20)
        ]

        # Education distribution
        all_edu = await self.db.execute(
            select(Candidate.education).where(Candidate.education.isnot(None))
        )
        edu_counter = Counter()
        for row in all_edu.all():
            if row[0]:
                for edu in row[0]:
                    degree = edu.get("degree", "Unknown") if isinstance(edu, dict) else "Unknown"
                    edu_counter[degree] += 1

        return {
            "total_candidates": total.scalar() or 0,
            "parsed_candidates": parsed.scalar() or 0,
            "top_skills": top_skills,
            "avg_experience_years": round(avg_exp.scalar() or 0, 1),
            "education_distribution": dict(edu_counter.most_common(10)),
        }
