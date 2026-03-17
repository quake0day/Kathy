from typing import Optional

import httpx
from fastapi import HTTPException

from app.schemas import EmailSummary, EmailDetail
from app.utils.email_parser import parse_outlook_message_summary, parse_outlook_message_detail

GRAPH_API_BASE = "https://graph.microsoft.com/v1.0/me"


async def list_messages(
    access_token: str,
    account_id: int,
    top: int = 50,
    skip: int = 0,
) -> list[EmailSummary]:
    params = {
        "$top": top,
        "$skip": skip,
        "$orderby": "receivedDateTime desc",
        "$select": "id,subject,from,bodyPreview,receivedDateTime,isRead",
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_API_BASE}/messages",
            headers={"Authorization": f"Bearer {access_token}"},
            params=params,
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Outlook token expired")
        response.raise_for_status()
        data = response.json()

    messages = []
    for msg in data.get("value", []):
        parsed = parse_outlook_message_summary(msg, account_id)
        messages.append(EmailSummary(**parsed))

    return messages


async def get_message(access_token: str, message_id: str, account_id: int) -> EmailDetail:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GRAPH_API_BASE}/messages/{message_id}",
            headers={"Authorization": f"Bearer {access_token}"},
            params={"$expand": "attachments"},
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Outlook token expired")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Message not found")
        response.raise_for_status()
        msg_data = response.json()

    parsed = parse_outlook_message_detail(msg_data, account_id)
    return EmailDetail(**parsed)


async def send_message(
    access_token: str,
    to: str,
    subject: str,
    body: str,
    in_reply_to: Optional[str] = None,
) -> dict:
    to_recipients = [{"emailAddress": {"address": addr.strip()}} for addr in to.split(",")]

    payload = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "Text",
                "content": body,
            },
            "toRecipients": to_recipients,
        },
        "saveToSentItems": True,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GRAPH_API_BASE}/sendMail",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Outlook token expired")
        response.raise_for_status()

    return {"status": "sent"}


async def reply_to_message(
    access_token: str,
    message_id: str,
    body: str,
) -> dict:
    payload = {
        "comment": body,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GRAPH_API_BASE}/messages/{message_id}/reply",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=30.0,
        )
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Outlook token expired")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Message not found")
        response.raise_for_status()

    return {"status": "replied"}
