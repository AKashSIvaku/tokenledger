from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.db import db

bearer = HTTPBearer(auto_error=False)

def current_user_id(cred: HTTPAuthorizationCredentials = Depends(bearer)) -> str:
    if cred is None:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        user = db.auth.get_user(cred.credentials).user
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user.id
