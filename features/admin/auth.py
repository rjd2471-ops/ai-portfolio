from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase import create_client

from core.config import get_settings

settings = get_settings()
supabase = create_client(settings.SUPABASE_URL, settings.SECRET_KEY)
bearer = HTTPBearer()


# Allow the request only if the token belongs to the admin.
def require_admin(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        user = supabase.auth.get_user(credentials.credentials).user
    except Exception:
        raise HTTPException(status_code=401, detail="Please log in again.")

    if not user or (user.email or "").lower() != settings.ADMIN_EMAIL.lower():
        raise HTTPException(status_code=403, detail="Not allowed.")
    return user