import os

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .auth import create_token, get_current_user, hash_password
from .database import get_db
from .models import Comment, User
from .schemas import (
    CommentCreate,
    CommentResponse,
    LoginRequest,
    LoginResponse,
    ProfileResponse,
)


app = FastAPI(
    title="Demo ZAP DevSecOps API",
    description="API mínima para laboratorio local. No usar en producción.",
)

# CORS intencionalmente permisivo para que ZAP y la clase puedan observar el riesgo.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/login", response_model=LoginResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()

    if not user or user.password_hash != hash_password(payload.password):
        # Mensaje descriptivo a propósito para el laboratorio.
        raise HTTPException(
            status_code=401,
            detail=f"Invalid username or password for user '{payload.username}'.",
        )

    token = create_token(user)

    # Cookie básica: sin Secure y accesible a JavaScript. Sirve para mostrar endurecimiento pendiente.
    response.set_cookie(
        key="lab_session",
        value=token,
        httponly=False,
        secure=False,
        samesite="lax",
        max_age=7200,
    )

    return LoginResponse(access_token=token)


@app.get("/api/profile", response_model=ProfileResponse)
def profile(current_user: User = Depends(get_current_user)):
    return ProfileResponse(
        id=current_user.id,
        username=current_user.username,
        full_name=current_user.full_name,
    )


@app.get("/api/comments", response_model=list[CommentResponse])
def list_comments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    comments = (
        db.query(Comment)
        .filter(Comment.user_id == current_user.id)
        .order_by(Comment.created_at.desc())
        .all()
    )
    return comments


@app.post("/api/comments", response_model=CommentResponse)
def create_comment(
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = payload.content.strip()

    # Validación mínima: evita vacío, pero deja pendiente longitud, normalización y filtros.
    if not content:
        raise HTTPException(status_code=400, detail="Comment content cannot be empty.")

    comment = Comment(user_id=current_user.id, content=content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
