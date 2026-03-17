from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import AIDraftRequest, AIDraftResponse
from app.auth.jwt import get_current_user
from app.services import email_service
from app.services.claude import draft_reply

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/draft-reply", response_model=AIDraftResponse)
async def generate_draft_reply(
    request: AIDraftRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email_detail = await email_service.get_email_detail(
        db=db,
        user_id=current_user.id,
        account_id=request.account_id,
        message_id=request.message_id,
    )

    draft_text, subject = await draft_reply(
        original_email=email_detail,
        tone=request.tone or "professional",
        instructions=request.instructions,
    )

    return AIDraftResponse(draft=draft_text, subject=subject)
