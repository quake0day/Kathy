import base64
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Optional

from bs4 import BeautifulSoup


def _get_gmail_header(headers: list[dict], name: str) -> str:
    for header in headers:
        if header.get("name", "").lower() == name.lower():
            return header.get("value", "")
    return ""


def _decode_gmail_body(data: str) -> str:
    if not data:
        return ""
    padded = data + "=" * (4 - len(data) % 4)
    try:
        return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
    except Exception:
        return ""


def _extract_gmail_body(payload: dict) -> tuple[str, str]:
    """Extract plain text and HTML body from Gmail message payload."""
    plain_body = ""
    html_body = ""

    mime_type = payload.get("mimeType", "")

    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data", "")
        plain_body = _decode_gmail_body(data)
    elif mime_type == "text/html":
        data = payload.get("body", {}).get("data", "")
        html_body = _decode_gmail_body(data)
    elif "parts" in payload:
        for part in payload["parts"]:
            part_mime = part.get("mimeType", "")
            if part_mime == "text/plain" and not plain_body:
                data = part.get("body", {}).get("data", "")
                plain_body = _decode_gmail_body(data)
            elif part_mime == "text/html" and not html_body:
                data = part.get("body", {}).get("data", "")
                html_body = _decode_gmail_body(data)
            elif "parts" in part:
                sub_plain, sub_html = _extract_gmail_body(part)
                if sub_plain and not plain_body:
                    plain_body = sub_plain
                if sub_html and not html_body:
                    html_body = sub_html

    if not plain_body and html_body:
        soup = BeautifulSoup(html_body, "html.parser")
        plain_body = soup.get_text(separator="\n", strip=True)

    return plain_body, html_body


def _extract_gmail_attachments(payload: dict) -> list[dict]:
    attachments = []
    if "parts" in payload:
        for part in payload["parts"]:
            filename = part.get("filename", "")
            if filename:
                attachments.append({
                    "filename": filename,
                    "mime_type": part.get("mimeType", ""),
                    "size": part.get("body", {}).get("size", 0),
                    "attachment_id": part.get("body", {}).get("attachmentId", ""),
                })
            if "parts" in part:
                attachments.extend(_extract_gmail_attachments(part))
    return attachments


def _parse_date(date_str: str) -> Optional[datetime]:
    if not date_str:
        return None
    try:
        return parsedate_to_datetime(date_str)
    except Exception:
        try:
            return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except Exception:
            return None


def parse_gmail_message_summary(msg: dict, account_id: int) -> dict:
    payload = msg.get("payload", {})
    headers = payload.get("headers", [])
    label_ids = msg.get("labelIds", [])

    return {
        "id": msg["id"],
        "account_id": account_id,
        "message_id": msg["id"],
        "subject": _get_gmail_header(headers, "Subject") or "(no subject)",
        "sender": _get_gmail_header(headers, "From"),
        "snippet": msg.get("snippet", ""),
        "date": _parse_date(_get_gmail_header(headers, "Date")),
        "is_read": "UNREAD" not in label_ids,
    }


def parse_gmail_message_detail(msg: dict, account_id: int) -> dict:
    payload = msg.get("payload", {})
    headers = payload.get("headers", [])
    label_ids = msg.get("labelIds", [])
    plain_body, html_body = _extract_gmail_body(payload)
    attachments = _extract_gmail_attachments(payload)

    to_header = _get_gmail_header(headers, "To")
    cc_header = _get_gmail_header(headers, "Cc")
    to_list = [addr.strip() for addr in to_header.split(",") if addr.strip()] if to_header else []
    cc_list = [addr.strip() for addr in cc_header.split(",") if addr.strip()] if cc_header else []

    return {
        "id": msg["id"],
        "account_id": account_id,
        "message_id": msg["id"],
        "subject": _get_gmail_header(headers, "Subject") or "(no subject)",
        "sender": _get_gmail_header(headers, "From"),
        "snippet": msg.get("snippet", ""),
        "body": plain_body,
        "html_body": html_body if html_body else None,
        "to": to_list,
        "cc": cc_list,
        "date": _parse_date(_get_gmail_header(headers, "Date")),
        "is_read": "UNREAD" not in label_ids,
        "attachments": attachments,
        "thread_id": msg.get("threadId"),
        "in_reply_to": _get_gmail_header(headers, "In-Reply-To") or None,
    }


def parse_outlook_message_summary(msg: dict, account_id: int) -> dict:
    sender_info = msg.get("from", {}).get("emailAddress", {})
    sender = f"{sender_info.get('name', '')} <{sender_info.get('address', '')}>".strip()

    return {
        "id": msg["id"],
        "account_id": account_id,
        "message_id": msg["id"],
        "subject": msg.get("subject", "(no subject)"),
        "sender": sender,
        "snippet": msg.get("bodyPreview", ""),
        "date": _parse_date(msg.get("receivedDateTime", "")),
        "is_read": msg.get("isRead", False),
    }


def parse_outlook_message_detail(msg: dict, account_id: int) -> dict:
    sender_info = msg.get("from", {}).get("emailAddress", {})
    sender = f"{sender_info.get('name', '')} <{sender_info.get('address', '')}>".strip()

    body_content = msg.get("body", {})
    body_type = body_content.get("contentType", "text")
    body_text = body_content.get("content", "")

    html_body = None
    plain_body = body_text
    if body_type.lower() == "html":
        html_body = body_text
        soup = BeautifulSoup(body_text, "html.parser")
        plain_body = soup.get_text(separator="\n", strip=True)

    to_list = [
        r.get("emailAddress", {}).get("address", "")
        for r in msg.get("toRecipients", [])
    ]
    cc_list = [
        r.get("emailAddress", {}).get("address", "")
        for r in msg.get("ccRecipients", [])
    ]

    attachments = []
    for att in msg.get("attachments", []):
        attachments.append({
            "filename": att.get("name", ""),
            "mime_type": att.get("contentType", ""),
            "size": att.get("size", 0),
            "attachment_id": att.get("id", ""),
        })

    return {
        "id": msg["id"],
        "account_id": account_id,
        "message_id": msg["id"],
        "subject": msg.get("subject", "(no subject)"),
        "sender": sender,
        "snippet": msg.get("bodyPreview", ""),
        "body": plain_body,
        "html_body": html_body,
        "to": to_list,
        "cc": cc_list,
        "date": _parse_date(msg.get("receivedDateTime", "")),
        "is_read": msg.get("isRead", False),
        "attachments": attachments,
        "thread_id": msg.get("conversationId"),
        "in_reply_to": msg.get("internetMessageHeaders", [{}])[0].get("value") if msg.get("internetMessageHeaders") else None,
    }
