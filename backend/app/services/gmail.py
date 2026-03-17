import base64
from email.mime.text import MIMEText
from typing import Optional

import httpx
from fastapi import HTTPException

from app.schemas import EmailSummary, EmailDetail
from app.utils.email_parser import parse_gmail_message_summary, parse_gmail_message_detail

GMAIL_API_BASE = "https://gmail.googleapis.com/gmail/v1/users/me"


async def list_messages(
    access_token: str,
    account_id: int,
    max_results: int = 50,
    page_token: Optional[str] = None,
) -> tuple[list[EmailSummary], Optional[str]]:
    params = {"maxResults": max_results}
    if page_token:
        params["pageToken"] = page_token

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GMAIL_API_BASE}/messages",
            headers={"Authorization": f"Bearer {access_token}"},
            params=params,
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Gmail token expired")
        response.raise_for_status()
        data = response.json()

        messages = []
        for msg_ref in data.get("messages", []):
            msg_response = await client.get(
                f"{GMAIL_API_BASE}/messages/{msg_ref['id']}",
                headers={"Authorization": f"Bearer {access_token}"},
                params={"format": "metadata", "metadataHeaders": ["From", "Subject", "Date"]},
                timeout=30.0,
            )
            if msg_response.status_code == 200:
                msg_data = msg_response.json()
                parsed = parse_gmail_message_summary(msg_data, account_id)
                messages.append(EmailSummary(**parsed))

    next_page_token = data.get("nextPageToken")
    return messages, next_page_token


async def get_message(access_token: str, message_id: str, account_id: int) -> EmailDetail:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GMAIL_API_BASE}/messages/{message_id}",
            headers={"Authorization": f"Bearer {access_token}"},
            params={"format": "full"},
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Gmail token expired")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Message not found")
        response.raise_for_status()
        msg_data = response.json()

    parsed = parse_gmail_message_detail(msg_data, account_id)
    return EmailDetail(**parsed)


async def send_message(
    access_token: str,
    to: str,
    subject: str,
    body: str,
    in_reply_to: Optional[str] = None,
    thread_id: Optional[str] = None,
) -> dict:
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    if in_reply_to:
        message["In-Reply-To"] = in_reply_to
        message["References"] = in_reply_to

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    payload = {"raw": raw}
    if thread_id:
        payload["threadId"] = thread_id

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GMAIL_API_BASE}/messages/send",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Gmail token expired")
        response.raise_for_status()
        return response.json()


def _extract_email(sender: str) -> str:
    """Extract email from 'Name <email>' format."""
    if "<" in sender and ">" in sender:
        return sender.split("<")[1].split(">")[0]
    return sender


async def reply_to_message(
    access_token: str,
    message_id: str,
    body: str,
    account_id: int,
) -> dict:
    original = await get_message(access_token, message_id, account_id)

    subject = original.subject
    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"

    reply_to = _extract_email(original.sender)

    return await send_message(
        access_token=access_token,
        to=reply_to,
        subject=subject,
        body=body,
        in_reply_to=original.message_id,
        thread_id=original.thread_id,
    )
