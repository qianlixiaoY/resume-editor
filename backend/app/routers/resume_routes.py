from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Resume, User
from app.schemas import ResumeOut, ResumeUpdate, default_resume_html

router = APIRouter(prefix="/api/resume", tags=["resume"])


def _get_or_create_resume_row(db: Session, user: User) -> Resume:
    row = db.execute(select(Resume).where(Resume.user_id == user.id)).scalar_one_or_none()
    if row is None:
        # Keep `data` populated for compatibility with older DB schema where `resumes.data` is NOT NULL
        row = Resume(user_id=user.id, data={}, html=default_resume_html())
        db.add(row)
        db.commit()
        db.refresh(row)
    if not row.html:
        row.html = default_resume_html()
        db.commit()
        db.refresh(row)
    return row


@router.get("", response_model=ResumeOut)
def get_resume(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Any:
    row = _get_or_create_resume_row(db, user)
    return ResumeOut(html=row.html)


@router.put("", response_model=ResumeOut)
def put_resume(
    body: ResumeUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Any:
    row = _get_or_create_resume_row(db, user)
    row.html = body.html
    db.commit()
    db.refresh(row)
    return ResumeOut(html=row.html)
