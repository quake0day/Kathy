from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import EmailSummary, EmailDetail, SendEmailRequest, ReplyRequest
from app.auth.jwt import get_current_user
from app.services import email_service

router = APIRouter(prefix="/api/emails", tags=["emails"])


@router.get("/")
async def get_unified_inbox(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    emails = await email_service.get_emails(db, current_user.id, page, per_page)
    return {"emails": emails, "total": len(emails)}


@router.get("/{account_id}/{message_id}", response_model=EmailDetail)
async def get_email_detail(
    account_id: int,
    message_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await email_service.get_email_detail(db, current_user.id, account_id, message_id)


@router.post("/{account_id}/send")
async def send_email(
    account_id: int,
    request: SendEmailRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await email_service.send_email(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
        to=request.to,
        subject=request.subject,
        body=request.body,
        in_reply_to=request.in_reply_to,
    )


@router.post("/{account_id}/{message_id}/reply")
async def reply_to_email(
    account_id: int,
    message_id: str,
    request: ReplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await email_service.reply_to_email(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
        message_id=message_id,
        body=request.body,
    )
