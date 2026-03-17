from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User, EmailAccount
from app.schemas import UserResponse
from app.auth.jwt import create_access_token, get_current_user
from app.auth.oauth_google import get_google_auth_url, handle_google_callback
from app.auth.oauth_microsoft import get_microsoft_auth_url, handle_microsoft_callback
from app.utils.encryption import encrypt_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _upsert_user(db: Session, email: str, display_name: str) -> User:
    user = db.query(User).filter(User.email == email).first()
    if user:
        user.display_name = display_name or user.display_name
        user.updated_at = datetime.utcnow()
    else:
        user = User(email=email, display_name=display_name)
        db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _upsert_email_account(
    db: Session,
    user_id: int,
    provider: str,
    email_address: str,
    access_token: str,
    refresh_token: str | None,
    expires_in: int | None,
    scope: str | None,
) -> EmailAccount:
    account = db.query(EmailAccount).filter(
        EmailAccount.user_id == user_id,
        EmailAccount.provider == provider,
        EmailAccount.email_address == email_address,
    ).first()

    token_expiry = None
    if expires_in:
        token_expiry = datetime.utcnow() + timedelta(seconds=int(expires_in))

    if account:
        account.access_token = encrypt_token(access_token)
        if refresh_token:
            account.refresh_token = encrypt_token(refresh_token)
        account.token_expiry = token_expiry
        account.scopes = scope
        account.updated_at = datetime.utcnow()
    else:
        account = EmailAccount(
            user_id=user_id,
            provider=provider,
            email_address=email_address,
            access_token=encrypt_token(access_token),
            refresh_token=encrypt_token(refresh_token) if refresh_token else None,
            token_expiry=token_expiry,
            scopes=scope,
        )
        db.add(account)

    db.commit()
    db.refresh(account)
    return account


@router.get("/google/login")
async def google_login():
    auth_url = get_google_auth_url()
    return RedirectResponse(url=auth_url)


@router.get("/google/callback")
async def google_callback(code: str, db: Session = Depends(get_db)):
    try:
        result = await handle_google_callback(code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Google OAuth failed: {str(e)}")

    user = _upsert_user(db, result["email"], result["name"])
    _upsert_email_account(
        db=db,
        user_id=user.id,
        provider="google",
        email_address=result["email"],
        access_token=result["access_token"],
        refresh_token=result.get("refresh_token"),
        expires_in=result.get("expires_in"),
        scope=result.get("scope"),
    )

    token = create_access_token(user.id)
    response = RedirectResponse(url=settings.FRONTEND_URL)
    response.set_cookie(
        key="kathy_session",
        value=token,
        httponly=True,
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=False,
    )
    return response


@router.get("/microsoft/login")
async def microsoft_login():
    auth_url = get_microsoft_auth_url()
    return RedirectResponse(url=auth_url)


@router.get("/microsoft/callback")
async def microsoft_callback(code: str, db: Session = Depends(get_db)):
    try:
        result = await handle_microsoft_callback(code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Microsoft OAuth failed: {str(e)}")

    user = _upsert_user(db, result["email"], result["name"])
    _upsert_email_account(
        db=db,
        user_id=user.id,
        provider="microsoft",
        email_address=result["email"],
        access_token=result["access_token"],
        refresh_token=result.get("refresh_token"),
        expires_in=result.get("expires_in"),
        scope=result.get("scope"),
    )

    token = create_access_token(user.id)
    response = RedirectResponse(url=settings.FRONTEND_URL)
    response.set_cookie(
        key="kathy_session",
        value=token,
        httponly=True,
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=False,
    )
    return response


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("kathy_session")
    return {"message": "Logged out successfully"}
