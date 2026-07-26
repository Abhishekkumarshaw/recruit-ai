"""
Authentication API Router

All auth endpoints: register, login, refresh, password reset,
email verification, profile management, and admin user operations.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.schemas import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UpdateProfileRequest,
    UpdateUserRoleRequest,
    UserListResponse,
    UserResponse,
)
from app.auth.service import AuthService
from app.core.permissions import UserRole, get_current_user, require_roles
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])
user_router = APIRouter(prefix="/users", tags=["User Management"])


# ─── Authentication Endpoints ──────────────────────────

@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201,
    summary="Register new user",
    description="Create a new user account with email and password. Returns JWT token pair.",
)
async def register(
    body: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.register(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
        role=body.role,
        department=body.department,
        phone=body.phone,
    )
    return TokenResponse(
        access_token=result["access_token"],
        refresh_token=result["refresh_token"],
        token_type=result["token_type"],
        expires_in=result["expires_in"],
        user=UserResponse.model_validate(result["user"]),
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="User login",
    description="Authenticate with email and password. Returns JWT token pair.",
)
async def login(
    body: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.login(email=body.email, password=body.password)
    return TokenResponse(
        access_token=result["access_token"],
        refresh_token=result["refresh_token"],
        token_type=result["token_type"],
        expires_in=result["expires_in"],
        user=UserResponse.model_validate(result["user"]),
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh token",
    description="Exchange a valid refresh token for a new token pair (token rotation).",
)
async def refresh_token(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.refresh_tokens(body.refresh_token)
    return TokenResponse(
        access_token=result["access_token"],
        refresh_token=result["refresh_token"],
        token_type=result["token_type"],
        expires_in=result["expires_in"],
        user=UserResponse.model_validate(result["user"]),
    )


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    summary="Request password reset",
    description="Send password reset email. Always returns success to prevent email enumeration.",
)
async def forgot_password(
    body: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.request_password_reset(body.email)
    return MessageResponse(message="If the email exists, a reset link has been sent.")


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password",
    description="Reset password using a valid reset token from email.",
)
async def reset_password(
    body: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.reset_password(body.token, body.new_password)
    return MessageResponse(message="Password has been reset successfully.")


@router.get(
    "/verify-email",
    response_model=MessageResponse,
    summary="Verify email address",
    description="Verify email using the token sent during registration.",
)
async def verify_email(
    token: str = Query(..., description="Email verification token"),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.verify_email(token)
    return MessageResponse(message="Email verified successfully.")


# ─── Current User Endpoints ────────────────────────────

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get the authenticated user's profile.",
)
async def get_me(current_user=Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Update profile",
    description="Update the authenticated user's profile fields.",
)
async def update_me(
    body: UpdateProfileRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user = await service.update_profile(
        user_id=current_user.id,
        full_name=body.full_name,
        department=body.department,
        phone=body.phone,
        avatar_url=body.avatar_url,
    )
    return UserResponse.model_validate(user)


@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change password",
    description="Change password (requires current password).",
)
async def change_password(
    body: ChangePasswordRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.change_password(
        user_id=current_user.id,
        current_password=body.current_password,
        new_password=body.new_password,
    )
    return MessageResponse(message="Password changed successfully.")


# ─── Admin User Management ─────────────────────────────

@user_router.get(
    "/",
    response_model=UserListResponse,
    summary="List all users (Admin)",
    description="Admin endpoint to list all users with filtering and pagination.",
)
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    role: Optional[UserRole] = Query(None),
    search: Optional[str] = Query(None, max_length=100),
    is_active: Optional[bool] = Query(None),
    admin=Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.HR_MANAGER)),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    result = await service.list_users(
        page=page, page_size=page_size, role=role, search=search, is_active=is_active
    )
    return UserListResponse(
        users=[UserResponse.model_validate(u) for u in result["users"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@user_router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID (Admin)",
)
async def get_user(
    user_id: UUID,
    admin=Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.HR_MANAGER)),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user = await service.get_user(user_id)
    return UserResponse.model_validate(user)


@user_router.patch(
    "/{user_id}/role",
    response_model=UserResponse,
    summary="Update user role (Super Admin)",
)
async def update_user_role(
    user_id: UUID,
    body: UpdateUserRoleRequest,
    admin=Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user = await service.update_user_role(user_id, body.role)
    return UserResponse.model_validate(user)


@user_router.post(
    "/{user_id}/deactivate",
    response_model=UserResponse,
    summary="Deactivate user (Super Admin)",
)
async def deactivate_user(
    user_id: UUID,
    admin=Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user = await service.deactivate_user(user_id)
    return UserResponse.model_validate(user)


@user_router.post(
    "/{user_id}/activate",
    response_model=UserResponse,
    summary="Activate user (Super Admin)",
)
async def activate_user(
    user_id: UUID,
    admin=Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user = await service.activate_user(user_id)
    return UserResponse.model_validate(user)


@user_router.get(
    "/stats/overview",
    summary="User statistics (Admin)",
    description="Get user count and role distribution statistics.",
)
async def user_stats(
    admin=Depends(require_roles(UserRole.SUPER_ADMIN, UserRole.HR_MANAGER)),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    return await service.get_user_stats()
