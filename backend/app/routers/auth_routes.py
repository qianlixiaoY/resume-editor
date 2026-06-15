from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user_out, hash_password, verify_password
from app.database import get_db
from app.models import Resume, User
from app.schemas import Token, UserCreate, UserOut, default_resume_html

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(body: UserCreate, db: Annotated[Session, Depends(get_db)]) -> Token:
    exists = db.execute(select(User).where(User.username == body.username)).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(username=body.username, hashed_password=hash_password(body.password))
    db.add(user)
    db.flush()
    # Keep `data` populated for compatibility with older DB schema where `resumes.data` is NOT NULL
    db.add(Resume(user_id=user.id, data={}, html=default_resume_html()))
    db.commit()
    token = create_access_token(user.id)
    return Token(access_token=token)


@router.post("/login", response_model=Token)
def login(body: UserCreate, db: Annotated[Session, Depends(get_db)]) -> Token:
    user = db.execute(select(User).where(User.username == body.username)).scalar_one_or_none()
    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def me(user: Annotated[UserOut, Depends(get_current_user_out)]) -> UserOut:
    return user
