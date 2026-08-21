"""Supabase Auth & Role-Based Access Control (RBAC) Service."""
import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.supabase_client import get_supabase
from app.schemas.auth import CurrentUser

logger = logging.getLogger(__name__)

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> CurrentUser:
    """
    Validates Supabase JWT token from the Authorization header and resolves the user's role.

    Raises:
        HTTPException 401: If token is missing, invalid, or expired.
    """
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization token. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    client = get_supabase()

    try:
        # Validate JWT token with Supabase Auth
        user_response = client.auth.get_user(token)
        if not user_response or not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id = str(user_response.user.id)
        email = user_response.user.email or ""

        # Fetch role from user_profiles table
        role = "user"
        profile_res = (
            client.table("user_profiles")
            .select("role")
            .eq("id", user_id)
            .execute()
        )
        if profile_res.data and len(profile_res.data) > 0:
            role = profile_res.data[0].get("role", "user")
        else:
            # Self-healing: if trigger didn't fire, insert default profile
            try:
                client.table("user_profiles").insert({
                    "id": user_id,
                    "email": email,
                    "role": "user",
                }).execute()
            except Exception:
                pass

        return CurrentUser(id=user_id, email=email, role=role)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"JWT verification error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_admin(
    current_user: CurrentUser = Depends(get_current_user),
) -> CurrentUser:
    """
    FastAPI dependency that restricts endpoint access strictly to Admin users.

    Raises:
        HTTPException 403: If user is authenticated but not an Admin.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Admin privileges required.",
        )
    return current_user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> CurrentUser | None:
    """Optional authentication dependency for mixed-access endpoints."""
    if not credentials:
        return None
    try:
        return get_current_user(credentials)
    except Exception:
        return None
