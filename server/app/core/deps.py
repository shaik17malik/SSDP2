from typing import Any, Callable, Dict, Optional
from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

from app.core.database import get_db
from app.core.errors import AppError
from app.core.security import decode_token
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc

bearer_scheme = HTTPBearer(auto_error=False)


async def _load_user_from_token(token: str) -> Dict[str, Any]:
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise AppError("TOKEN_EXPIRED", "Authentication token has expired.", status_code=401)
    except jwt.InvalidTokenError:
        raise AppError("INVALID_TOKEN", "Invalid authentication token.", status_code=401)

    user_id = payload.get("sub")
    if not user_id:
        raise AppError("INVALID_TOKEN", "Invalid authentication token subject.", status_code=401)

    db = get_db()
    # Check revoked tokens
    revoked = await db.revoked_tokens.find_one({"token": token})
    if revoked:
        raise AppError("TOKEN_REVOKED", "Session has been logged out.", status_code=401)

    user = await db.users.find_one({"_id": to_object_id(user_id, "user_id")})
    if not user:
        raise AppError("USER_NOT_FOUND", "Authenticated user not found.", status_code=401)
    if not user.get("is_active", True):
        raise AppError("ACCOUNT_DISABLED", "This user account has been deactivated.", status_code=403)
    return serialize_doc(user, exclude=["password_hash"])


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> Dict[str, Any]:
    if not credentials or not credentials.credentials:
        raise AppError("UNAUTHORIZED", "Authentication credentials required.", status_code=401)
    return await _load_user_from_token(credentials.credentials)


async def get_optional_user(
    authorization: Optional[str] = Header(default=None),
) -> Optional[Dict[str, Any]]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        return None
    try:
        return await _load_user_from_token(token)
    except AppError:
        return None


def require_roles(*roles: str) -> Callable:
    async def _role_checker(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if current_user.get("role") not in roles:
            raise AppError(
                "FORBIDDEN",
                f"Access denied. Requires one of roles: {', '.join(roles)}.",
                status_code=403,
            )
        return current_user

    return _role_checker
