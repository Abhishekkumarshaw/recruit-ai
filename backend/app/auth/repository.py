from typing import Optional
from sqlalchemy import select
from app.core.repository import BaseRepository
from app.auth.models import User

class UserRepository(BaseRepository[User]):
    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(self.model).where(self.model.email == email)
        )
        return result.scalars().first()
