"""Auth router for current user profile and role inspection."""
from fastapi import APIRouter, Depends
from app.services.auth_service import get_current_user
from app.schemas.auth import CurrentUser, UserProfileOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=UserProfileOut)
def get_me(current_user: CurrentUser = Depends(get_current_user)):
    """Returns the authenticated user's profile and RBAC role."""
    return UserProfileOut(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role,
        created_at="",
    )
