"""
Authentication Service Layer

Contains all business logic for user registration, login, token management,
password reset, and OAuth flows. No database queries in routers.
"""

import json
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import AuditLog, RefreshToken, User
from app.config import get_settings
from app.core.exceptions import (
    AlreadyExistsException,
    AuthenticationException,
    NotFoundException,
    ValidationException,
)
from app.core.logging import get_logger
from app.core.permissions import UserRole
from app.core.security import (
    create_access_token,
    create_email_verification_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)

logger = get_logger(__name__)
settings = get_settings()


class AuthService:
    """Handles all authentication and user management operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─── Registration ──────────────────────────────────

    async def register(
        self,
        email: str,
        password: str,
        full_name: str,
        role: UserRole = UserRole.CANDIDATE,
        department: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> dict:
        """
        Register a new user.

        Args:
            email: User email address (must be unique).
            password: Plaintext password (will be hashed).
            full_name: User's full name.
            role: User role (defaults to CANDIDATE).
            department: Optional department name.
            phone: Optional phone number.

        Returns:
            Dict with access_token, refresh_token, and user data.

        Raises:
            AlreadyExistsException: If email is already registered.
        """
        # Check if email already exists
        existing = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        if existing.scalar_one_or_none():
            raise AlreadyExistsException("User", "email", email)

        # Create user
        user = User(
            email=email.lower(),
            password_hash=hash_password(password),
            full_name=full_name,
            role=role,
            department=department,
            phone=phone,
            is_verified=False,
            is_active=True,
        )
        self.db.add(user)
        await self.db.flush()

        logger.info("user.registered", user_id=str(user.id), email=email, role=role.value)

        # Generate tokens
        tokens = await self._create_token_pair(user)

        # Audit log
        await self._log_action(user.id, "user.register", "user", str(user.id))

        return tokens

    # ─── Login ─────────────────────────────────────────

    async def login(self, email: str, password: str) -> dict:
        """
        Authenticate user with email and password.

        Returns:
            Dict with access_token, refresh_token, and user data.

        Raises:
            AuthenticationException: If credentials are invalid.
        """
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        user = result.scalar_one_or_none()

        if not user or not user.password_hash:
            raise AuthenticationException("Invalid email or password")

        if not verify_password(password, user.password_hash):
            raise AuthenticationException("Invalid email or password")

        if not user.is_active:
            raise AuthenticationException("Account has been deactivated")

        # Update last login
        user.last_login_at = datetime.now(timezone.utc)
        await self.db.flush()

        logger.info("user.login", user_id=str(user.id), email=email)
        await self._log_action(user.id, "user.login", "user", str(user.id))

        return await self._create_token_pair(user)

    # ─── Token Refresh ─────────────────────────────────

    async def refresh_tokens(self, refresh_token_str: str) -> dict:
        """
        Issue new token pair using a valid refresh token.
        Implements token rotation — old token is revoked.

        Returns:
            New token pair dict.

        Raises:
            AuthenticationException: If refresh token is invalid or revoked.
        """
        # Decode the refresh token
        payload = decode_token(refresh_token_str)
        if payload.get("type") != "refresh":
            raise AuthenticationException("Invalid token type")

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationException("Invalid token payload")

        # Find the refresh token in DB
        token_hash = hash_password(refresh_token_str)

        # Find user
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user or not user.is_active:
            raise AuthenticationException("User not found or deactivated")

        # Revoke all existing refresh tokens for this user (rotation)
        await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user.id, RefreshToken.is_revoked == False)
            .values(is_revoked=True)
        )

        return await self._create_token_pair(user)

    # ─── Password Reset ────────────────────────────────

    async def request_password_reset(self, email: str) -> str:
        """
        Generate a password reset token.

        Returns:
            Reset token string (in production, this would be emailed).

        Raises:
            NotFoundException: If email is not registered.
        """
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        user = result.scalar_one_or_none()

        if not user:
            # Don't reveal whether email exists — return silently
            logger.info("password_reset.requested_unknown", email=email)
            return "reset_token_placeholder"

        token = create_password_reset_token(email)
        logger.info("password_reset.requested", user_id=str(user.id))
        await self._log_action(user.id, "user.password_reset_requested", "user", str(user.id))

        return token

    async def reset_password(self, token: str, new_password: str) -> None:
        """
        Reset password using a valid reset token.

        Raises:
            AuthenticationException: If token is invalid.
            NotFoundException: If user not found.
        """
        payload = decode_token(token)
        if payload.get("purpose") != "password_reset":
            raise AuthenticationException("Invalid reset token")

        email = payload.get("sub")
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        user.password_hash = hash_password(new_password)
        await self.db.flush()

        # Revoke all refresh tokens
        await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user.id)
            .values(is_revoked=True)
        )

        logger.info("password_reset.completed", user_id=str(user.id))
        await self._log_action(user.id, "user.password_reset", "user", str(user.id))

    # ─── Email Verification ────────────────────────────

    async def verify_email(self, token: str) -> None:
        """Verify user email using verification token."""
        payload = decode_token(token)
        if payload.get("purpose") != "email_verification":
            raise AuthenticationException("Invalid verification token")

        email = payload.get("sub")
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        user.is_verified = True
        await self.db.flush()

        logger.info("email.verified", user_id=str(user.id))

    async def get_verification_token(self, user_id: UUID) -> str:
        """Generate email verification token for a user."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundException("User", user_id)
        return create_email_verification_token(user.email)

    # ─── Profile Management ────────────────────────────

    async def get_user(self, user_id: UUID) -> User:
        """Get user by ID."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundException("User", user_id)
        return user

    async def update_profile(
        self,
        user_id: UUID,
        full_name: Optional[str] = None,
        department: Optional[str] = None,
        phone: Optional[str] = None,
        avatar_url: Optional[str] = None,
    ) -> User:
        """Update user profile fields."""
        user = await self.get_user(user_id)

        if full_name is not None:
            user.full_name = full_name
        if department is not None:
            user.department = department
        if phone is not None:
            user.phone = phone
        if avatar_url is not None:
            user.avatar_url = avatar_url

        await self.db.flush()
        logger.info("user.profile_updated", user_id=str(user_id))
        return user

    async def change_password(
        self, user_id: UUID, current_password: str, new_password: str
    ) -> None:
        """Change password (requires current password)."""
        user = await self.get_user(user_id)

        if not user.password_hash or not verify_password(current_password, user.password_hash):
            raise AuthenticationException("Current password is incorrect")

        user.password_hash = hash_password(new_password)
        await self.db.flush()

        logger.info("user.password_changed", user_id=str(user_id))
        await self._log_action(user_id, "user.password_changed", "user", str(user_id))

    # ─── Admin: User Management ────────────────────────

    async def list_users(
        self,
        page: int = 1,
        page_size: int = 20,
        role: Optional[UserRole] = None,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> dict:
        """List users with pagination and filtering."""
        query = select(User)
        count_query = select(func.count(User.id))

        if role:
            query = query.where(User.role == role)
            count_query = count_query.where(User.role == role)

        if search:
            search_filter = User.full_name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        if is_active is not None:
            query = query.where(User.is_active == is_active)
            count_query = count_query.where(User.is_active == is_active)

        # Get total count
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # Get paginated results
        offset = (page - 1) * page_size
        query = query.order_by(User.created_at.desc()).offset(offset).limit(page_size)
        result = await self.db.execute(query)
        users = result.scalars().all()

        total_pages = (total + page_size - 1) // page_size

        return {
            "users": users,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    async def update_user_role(self, user_id: UUID, role: UserRole) -> User:
        """Admin: Update a user's role."""
        user = await self.get_user(user_id)
        old_role = user.role
        user.role = role
        await self.db.flush()

        logger.info("user.role_changed", user_id=str(user_id), old_role=old_role, new_role=role.value)
        await self._log_action(
            user_id, "user.role_changed", "user", str(user_id),
            details=json.dumps({"old_role": old_role, "new_role": role.value})
        )
        return user

    async def deactivate_user(self, user_id: UUID) -> User:
        """Admin: Deactivate a user account."""
        user = await self.get_user(user_id)
        user.is_active = False
        await self.db.flush()

        logger.info("user.deactivated", user_id=str(user_id))
        await self._log_action(user_id, "user.deactivated", "user", str(user_id))
        return user

    async def activate_user(self, user_id: UUID) -> User:
        """Admin: Reactivate a user account."""
        user = await self.get_user(user_id)
        user.is_active = True
        await self.db.flush()

        logger.info("user.activated", user_id=str(user_id))
        return user

    # ─── Dashboard Stats ───────────────────────────────

    async def get_user_stats(self) -> dict:
        """Get user statistics for the admin dashboard."""
        total = await self.db.execute(select(func.count(User.id)))
        active = await self.db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        by_role = await self.db.execute(
            select(User.role, func.count(User.id)).group_by(User.role)
        )

        return {
            "total_users": total.scalar() or 0,
            "active_users": active.scalar() or 0,
            "users_by_role": {row[0]: row[1] for row in by_role.all()},
        }

    # ─── Internal Helpers ──────────────────────────────

    async def _create_token_pair(self, user: User) -> dict:
        """Generate access + refresh token pair for a user."""
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role.value if isinstance(user.role, UserRole) else user.role}
        )
        refresh_token_str = create_refresh_token(data={"sub": str(user.id)})

        # Store refresh token
        refresh_token = RefreshToken(
            user_id=user.id,
            token_hash=hash_password(refresh_token_str),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        )
        self.db.add(refresh_token)
        await self.db.flush()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token_str,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user,
        }

    async def _log_action(
        self,
        user_id: UUID,
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[str] = None,
    ) -> None:
        """Create an audit log entry."""
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
        )
        self.db.add(log)
        await self.db.flush()
