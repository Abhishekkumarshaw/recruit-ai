"""
Role-Based Access Control (RBAC)

Defines user roles, permission matrices, and FastAPI dependencies
for enforcing access control on endpoints.
"""

import enum
from functools import wraps
from typing import List, Optional

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.core.security import get_current_user_id


class UserRole(str, enum.Enum):
    """Enumeration of all user roles in the platform."""
    SUPER_ADMIN = "super_admin"
    HR_MANAGER = "hr_manager"
    RECRUITER = "recruiter"
    INTERVIEWER = "interviewer"
    CANDIDATE = "candidate"


# ─── Permission Matrix ─────────────────────────────────
# Defines which roles can access which resource categories.
PERMISSION_MATRIX = {
    "admin": [UserRole.SUPER_ADMIN],
    "manage_users": [UserRole.SUPER_ADMIN],
    "manage_jobs": [UserRole.SUPER_ADMIN, UserRole.HR_MANAGER, UserRole.RECRUITER],
    "view_jobs": [
        UserRole.SUPER_ADMIN, UserRole.HR_MANAGER,
        UserRole.RECRUITER, UserRole.INTERVIEWER, UserRole.CANDIDATE,
    ],
    "manage_candidates": [UserRole.SUPER_ADMIN, UserRole.HR_MANAGER, UserRole.RECRUITER],
    "view_candidates": [
        UserRole.SUPER_ADMIN, UserRole.HR_MANAGER,
        UserRole.RECRUITER, UserRole.INTERVIEWER,
    ],
    "run_matching": [UserRole.SUPER_ADMIN, UserRole.HR_MANAGER, UserRole.RECRUITER],
    "view_matching": [
        UserRole.SUPER_ADMIN, UserRole.HR_MANAGER,
        UserRole.RECRUITER, UserRole.INTERVIEWER,
    ],
    "manage_interviews": [
        UserRole.SUPER_ADMIN, UserRole.HR_MANAGER,
        UserRole.RECRUITER, UserRole.INTERVIEWER,
    ],
    "view_analytics": [UserRole.SUPER_ADMIN, UserRole.HR_MANAGER, UserRole.RECRUITER],
    "generate_reports": [UserRole.SUPER_ADMIN, UserRole.HR_MANAGER],
    "upload_resume": [UserRole.CANDIDATE, UserRole.SUPER_ADMIN, UserRole.HR_MANAGER, UserRole.RECRUITER],
    "view_own_profile": [
        UserRole.SUPER_ADMIN, UserRole.HR_MANAGER,
        UserRole.RECRUITER, UserRole.INTERVIEWER, UserRole.CANDIDATE,
    ],
}


async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """
    FastAPI dependency: Fetch the full User object from database
    using the JWT-extracted user_id.
    """
    # Import here to avoid circular imports
    from app.auth.models import User

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    return user


def require_roles(*roles: UserRole):
    """
    FastAPI dependency factory that restricts access to specific roles.

    Usage:
        @router.get("/admin", dependencies=[Depends(require_roles(UserRole.SUPER_ADMIN))])
        async def admin_endpoint(): ...

    Or as a parameter dependency:
        async def endpoint(user = Depends(require_roles(UserRole.HR_MANAGER, UserRole.SUPER_ADMIN))):
    """
    async def role_checker(
        user_id: str = Depends(get_current_user_id),
        db: AsyncSession = Depends(get_db),
    ):
        from app.auth.models import User

        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is deactivated",
            )

        if UserRole(user.role) not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {[r.value for r in roles]}",
            )

        return user

    return role_checker


def check_permission(permission: str, user_role: UserRole) -> bool:
    """Check if a role has a specific permission."""
    allowed_roles = PERMISSION_MATRIX.get(permission, [])
    return user_role in allowed_roles


def require_permission(permission: str):
    """
    FastAPI dependency factory that checks permission matrix.

    Usage:
        @router.post("/jobs", dependencies=[Depends(require_permission("manage_jobs"))])
    """
    async def permission_checker(
        user_id: str = Depends(get_current_user_id),
        db: AsyncSession = Depends(get_db),
    ):
        from app.auth.models import User

        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is deactivated",
            )

        if not check_permission(permission, UserRole(user.role)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: '{permission}' not granted to role '{user.role}'",
            )

        return user

    return permission_checker
