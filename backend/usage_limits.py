import os
from fastapi import HTTPException
from sqlalchemy.orm import Session
from database.models import Applicant, Job, AgentState, User

LIMIT_USAGE = os.getenv("LIMIT_USAGE", "0") == "1"
UNLIMITED_EMAIL = "ahmedibrhm32@gmail.com"
CONTACT_EMAIL = "ahmedibrhm32@gmail.com"

MAX_APPLICANTS = 10
MAX_JOBS = 4
MAX_CHATS_PER_JOB = 3
MAX_MESSAGES_PER_CHAT = 4


def is_limited(user: User) -> bool:
    if not LIMIT_USAGE:
        return False
    return user.email != UNLIMITED_EMAIL


def enforce_applicant_limit(db: Session, user: User):
    if not is_limited(user):
        return
    count = db.query(Applicant).filter(Applicant.user_id == user.user_id).count()
    if count >= MAX_APPLICANTS:
        raise HTTPException(
            status_code=403,
            detail=f"Usage limit reached. Contact {CONTACT_EMAIL} for more quota."
        )


def enforce_job_limit(db: Session, user: User):
    if not is_limited(user):
        return
    count = db.query(Job).filter(Job.user_id == user.user_id).count()
    if count >= MAX_JOBS:
        raise HTTPException(
            status_code=403,
            detail=f"Usage limit reached. Contact {CONTACT_EMAIL} for more quota."
        )


def enforce_chat_limit(db: Session, user: User, job_id: str):
    if not is_limited(user):
        return
    count = db.query(AgentState).filter(
        AgentState.user_id == user.user_id,
        AgentState.job_id == job_id
    ).count()
    if count >= MAX_CHATS_PER_JOB:
        raise HTTPException(
            status_code=403,
            detail=f"Usage limit reached. Contact {CONTACT_EMAIL} for more quota."
        )
