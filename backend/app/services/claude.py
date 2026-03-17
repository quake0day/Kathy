from typing import Optional

import anthropic
from fastapi import HTTPException

from app.config import settings
from app.schemas import EmailDetail

SYSTEM_PROMPT = (
    "You are a helpful email assistant. Draft a reply to the following email. "
    "Match the appropriate tone and be concise. Address all points raised in the original email."
)


async def draft_reply(
    original_email: EmailDetail,
    tone: str = "professional",
    instructions: Optional[str] = None,
) -> tuple[str, str]:
    """Draft a reply to the given email using Claude.

    Returns:
        tuple of (draft_body, subject)
    """
    if not settings.ANTHROPIC_API_KEY:
        raise HTTPException(status_code=500, detail="Anthropic API key not configured")

    user_message_parts = [
        f"Original email from: {original_email.sender}",
        f"Subject: {original_email.subject}",
        f"Body:\n{original_email.body}",
        f"\nTone: {tone}",
    ]

    if instructions:
        user_message_parts.append(f"\nAdditional instructions: {instructions}")

    user_message_parts.append(
        "\nPlease draft a reply. Only provide the reply body text, "
        "do not include subject line or email headers."
    )

    user_message = "\n".join(user_message_parts)

    try:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        message = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_message}
            ],
        )

        draft_text = message.content[0].text

        subject = original_email.subject
        if not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"

        return draft_text, subject

    except anthropic.APIError as e:
        raise HTTPException(status_code=502, detail=f"Claude API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate draft: {str(e)}")
