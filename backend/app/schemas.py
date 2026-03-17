from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    email: str
    display_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EmailAccountResponse(BaseModel):
    id: int
    user_id: int
    provider: str
    email_address: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EmailSummary(BaseModel):
    id: str
    account_id: int
    message_id: str
    subject: str
    sender: str
    snippet: str
    date: Optional[datetime] = None
    is_read: bool = False


class EmailDetail(BaseModel):
    id: str
    account_id: int
    message_id: str
    subject: str
    sender: str
    snippet: str
    body: str
    html_body: Optional[str] = None
    to: list[str] = []
    cc: list[str] = []
    date: Optional[datetime] = None
    is_read: bool = False
    attachments: list[dict] = []
    thread_id: Optional[str] = None
    in_reply_to: Optional[str] = None


class AIDraftRequest(BaseModel):
    account_id: int
    message_id: str
    tone: Optional[str] = "professional"
    instructions: Optional[str] = None


class AIDraftResponse(BaseModel):
    draft: str
    subject: str


class SendEmailRequest(BaseModel):
    to: str
    subject: str
    body: str
    cc: Optional[str] = None
    in_reply_to: Optional[str] = None


class ReplyRequest(BaseModel):
    body: str


class TokenData(BaseModel):
    user_id: int
