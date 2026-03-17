from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import EmailAccount
from app.schemas import EmailSummary, EmailDetail
from app.services import gmail, outlook
from app.utils.encryption import decrypt_token, encrypt_token
from app.auth.oauth_google import refresh_google_token
from app.auth.oauth_microsoft import refresh_microsoft_token


async def _ensure_valid_token(db: Session, account: EmailAccount) -> str:
    """Refresh the access token if it is expired or about to expire."""
    access_token = decrypt_token(account.access_token)

    if account.token_expiry and account.token_expiry < datetime.utcnow() + timedelta(minutes=5):
        refresh_tok = decrypt_token(account.refresh_token) if account.refresh_token else None
        if not refresh_tok:
            raise HTTPException(status_code=401, detail="Token expired and no refresh token available. Please re-authenticate.")

        try:
            if account.provider == "google":
                token_data = await refresh_google_token(refresh_tok)
            elif account.provider == "microsoft":
                token_data = await refresh_microsoft_token(refresh_tok)
            else:
                raise HTTPException(status_code=400, detail=f"Unknown provider: {account.provider}")

            access_token = token_data["access_token"]
            account.access_token = encrypt_token(access_token)
            if token_data.get("refresh_token"):
                account.refresh_token = encrypt_token(token_data["refresh_token"])
            expires_in = token_data.get("expires_in", 3600)
            account.token_expiry = datetime.utcnow() + timedelta(seconds=int(expires_in))
            account.updated_at = datetime.utcnow()
            db.commit()
        except Exception as e:
            raise HTTPException(status_code=401, detail=f"Failed to refresh token: {str(e)}")

    return access_token


def _get_user_accounts(db: Session, user_id: int) -> list[EmailAccount]:
    return db.query(EmailAccount).filter(EmailAccount.user_id == user_id).all()


def _get_account(db: Session, user_id: int, account_id: int) -> EmailAccount:
    account = db.query(EmailAccount).filter(
        EmailAccount.id == account_id,
        EmailAccount.user_id == user_id,
    ).first()
    if not account:
        raise HTTPException(status_code=404, detail="Email account not found")
    return account


async def get_emails(
    db: Session,
    user_id: int,
    page: int = 1,
    per_page: int = 50,
) -> list[EmailSummary]:
    accounts = _get_user_accounts(db, user_id)
    if not accounts:
        return []

    all_messages: list[EmailSummary] = []

    for account in accounts:
        try:
            access_token = await _ensure_valid_token(db, account)

            if account.provider == "google":
                messages, _ = await gmail.list_messages(
                    access_token=access_token,
                    account_id=account.id,
                    max_results=per_page,
                )
                all_messages.extend(messages)
            elif account.provider == "microsoft":
                skip = (page - 1) * per_page
                messages = await outlook.list_messages(
                    access_token=access_token,
                    account_id=account.id,
                    top=per_page,
                    skip=skip,
                )
                all_messages.extend(messages)
        except HTTPException:
            raise
        except Exception:
            continue

    all_messages.sort(key=lambda m: m.date or datetime.min, reverse=True)
    start = (page - 1) * per_page
    return all_messages[start : start + per_page]


async def get_email_detail(
    db: Session,
    user_id: int,
    account_id: int,
    message_id: str,
) -> EmailDetail:
    account = _get_account(db, user_id, account_id)
    access_token = await _ensure_valid_token(db, account)

    if account.provider == "google":
        return await gmail.get_message(access_token, message_id, account.id)
    elif account.provider == "microsoft":
        return await outlook.get_message(access_token, message_id, account.id)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {account.provider}")


async def send_email(
    db: Session,
    user_id: int,
    account_id: int,
    to: str,
    subject: str,
    body: str,
    in_reply_to: str | None = None,
) -> dict:
    account = _get_account(db, user_id, account_id)
    access_token = await _ensure_valid_token(db, account)

    if account.provider == "google":
        return await gmail.send_message(access_token, to, subject, body, in_reply_to)
    elif account.provider == "microsoft":
        return await outlook.send_message(access_token, to, subject, body, in_reply_to)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {account.provider}")


async def reply_to_email(
    db: Session,
    user_id: int,
    account_id: int,
    message_id: str,
    body: str,
) -> dict:
    account = _get_account(db, user_id, account_id)
    access_token = await _ensure_valid_token(db, account)

    if account.provider == "google":
        return await gmail.reply_to_message(access_token, message_id, body, account.id)
    elif account.provider == "microsoft":
        return await outlook.reply_to_message(access_token, message_id, body)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {account.provider}")
