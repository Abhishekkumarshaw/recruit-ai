from typing import Optional, List
from uuid import UUID
from sqlalchemy import select, func, and_
from app.core.repository import BaseRepository
from app.jobs.models import Job, JobApplication, Interview, JobStatus, WorkMode

class JobRepository(BaseRepository[Job]):
    async def list_jobs(
        self,
        skip: int = 0,
        limit: int = 20,
        status: Optional[JobStatus] = None,
        department: Optional[str] = None,
        work_mode: Optional[WorkMode] = None,
        search: Optional[str] = None,
    ) -> List[Job]:
        query = select(self.model)
        
        if status:
            query = query.where(self.model.status == status)
        if department:
            query = query.where(self.model.department == department)
        if work_mode:
            query = query.where(self.model.work_mode == work_mode)
        if search:
            query = query.where(self.model.title.ilike(f"%{search}%"))
            
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count_jobs(
        self,
        status: Optional[JobStatus] = None,
        department: Optional[str] = None,
        work_mode: Optional[WorkMode] = None,
        search: Optional[str] = None,
    ) -> int:
        query = select(func.count(self.model.id))
        if status:
            query = query.where(self.model.status == status)
        if department:
            query = query.where(self.model.department == department)
        if work_mode:
            query = query.where(self.model.work_mode == work_mode)
        if search:
            query = query.where(self.model.title.ilike(f"%{search}%"))
            
        result = await self.session.execute(query)
        return result.scalar() or 0

class ApplicationRepository(BaseRepository[JobApplication]):
    async def get_by_job_and_candidate(self, job_id: UUID, candidate_id: UUID) -> Optional[JobApplication]:
        result = await self.session.execute(
            select(self.model).where(
                and_(
                    self.model.job_id == job_id,
                    self.model.candidate_id == candidate_id
                )
            )
        )
        return result.scalars().first()
        
    async def list_by_job(self, job_id: UUID) -> List[JobApplication]:
        result = await self.session.execute(
            select(self.model).where(self.model.job_id == job_id)
        )
        return list(result.scalars().all())

class InterviewRepository(BaseRepository[Interview]):
    async def list_by_application(self, application_id: UUID) -> List[Interview]:
        result = await self.session.execute(
            select(self.model).where(self.model.application_id == application_id)
        )
        return list(result.scalars().all())
