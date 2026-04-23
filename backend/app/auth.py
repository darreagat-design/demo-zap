import hashlib
import os
from datetime import datetime, timedelta, timezone

from fastapi import Depends, Header, HTTPException, Request
from itsdangerous import BadSignature, URLSafeSerializer
from sqlalchemy.orm import Session

from .database import get_db
from .models import User


TOKEN_SECRET = os.getenv("LAB_TOKEN_SECRET", "local-demo-secret")
serializer = URLSafeSerializer(TOKEN_SECRET, salt="demo-zap-token")


def hash_password(password: str) -> str:
    # Hash simple para demo local. En producción se usaría bcrypt/argon2 con salt.
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def create_token(user: User) -> str:
    payload = {
        "user_id": user.id,
        "username": user.username,
        "expires_at": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
    }
    return serializer.dumps(payload)


def get_current_user(
    request: Request,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1]
    elif request.cookies.get("lab_session"):
        token = request.cookies.get("lab_session")

    if not token:
        raise HTTPException(status_code=401, detail="Missing token. Send Authorization: Bearer <token>.")

    try:
        payload = serializer.loads(token)
        expires_at = datetime.fromisoformat(payload["expires_at"])
    except (BadSignature, KeyError, ValueError) as exc:
        raise HTTPException(status_code=401, detail=f"Invalid token: {exc}") from exc

    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Token expired. Please login again.")

    user = db.get(User, payload["user_id"])
    if not user:
        raise HTTPException(status_code=401, detail=f"User id {payload['user_id']} no longer exists.")

    return user
