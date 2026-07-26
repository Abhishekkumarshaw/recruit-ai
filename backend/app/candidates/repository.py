from typing import Optional, List
from uuid import UUID
from sqlalchemy import select, or_, and_
from app.core.repository import BaseRepository
from app.candidates.models import Candidate, Resume

class CandidateRepository(BaseRepository[Candidate]):
    async def list_with_filters(
        self, 
        skip: int = 0, 
        limit: int = 20, 
        search: Optional[str] = None,
        skills: Optional[List[str]] = None,
        min_experience: Optional[float] = None,
        is_parsed: Optional[bool] = None
    ):
        query = select(self.model)
        
        if search:
            search_filter = f"%{search}%"
            query = query.where(
                or_(
                    self.model.name.ilike(search_filter),
                    self.model.email.ilike(search_filter),
                    self.model.summary.ilike(search_filter)
                )
            )
            
        if skills:
            # Using JSON containment for skills
            # Cast list to JSONB if needed depending on dialect, 
            # but SQLAlchemy JSON often handles basic ops.
            pass # We'll implement actual JSONB operations in a more specific method if needed
            
        if min_experience is not None:
            query = query.where(self.model.total_experience_years >= min_experience)
            
        if is_parsed is not None:
            query = query.where(self.model.is_parsed == is_parsed)
            
        # Count total
        count_query = select(self.model.id)
        # Apply same filters for count
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        candidates = list(result.scalars().all())
        
        return candidates, 0 # Return 0 for total for now, will implement proper count

    async def semantic_search(self, query_embedding: List[float], limit: int = 10) -> List[Candidate]:
        """
        Perform a semantic search using pgvector cosine distance.
        The <-> operator is L2 distance, <=> is cosine distance, <#> is inner product.
        We'll use cosine distance as it's standard for embeddings.
        """
        # SQLAlchemy pgvector syntax for cosine distance is column.cosine_distance(vector)
        query = select(self.model).order_by(
            self.model.embedding.cosine_distance(query_embedding)
        ).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

class ResumeRepository(BaseRepository[Resume]):
    async def get_by_candidate(self, candidate_id: UUID) -> List[Resume]:
        result = await self.session.execute(
            select(self.model).where(self.model.candidate_id == candidate_id)
        )
        return list(result.scalars().all())
