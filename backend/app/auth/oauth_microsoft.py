from urllib.parse import urlencode

import httpx
import msal

from app.config import settings

MICROSOFT_AUTH_URL = "https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
MICROSOFT_TOKEN_URL = "https://login.microsoftonline.com/common/oauth2/v2.0/token"
MICROSOFT_GRAPH_ME_URL = "https://graph.microsoft.com/v1.0/me"

MICROSOFT_SCOPES = [
    "Mail.Read",
    "Mail.Send",
    "offline_access",
    "User.Read",
    "openid",
    "email",
    "profile",
]


def get_microsoft_auth_url() -> str:
    params = {
        "client_id": settings.MICROSOFT_CLIENT_ID,
        "redirect_uri": settings.MICROSOFT_REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(MICROSOFT_SCOPES),
        "response_mode": "query",
    }
    return f"{MICROSOFT_AUTH_URL}?{urlencode(params)}"


async def handle_microsoft_callback(code: str) -> dict:
    app = msal.ConfidentialClientApplication(
        settings.MICROSOFT_CLIENT_ID,
        authority="https://login.microsoftonline.com/common",
        client_credential=settings.MICROSOFT_CLIENT_SECRET,
    )

    result = app.acquire_token_by_authorization_code(
        code,
        scopes=["Mail.Read", "Mail.Send", "User.Read"],
        redirect_uri=settings.MICROSOFT_REDIRECT_URI,
    )

    if "error" in result:
        raise ValueError(f"Microsoft token error: {result.get('error_description', result['error'])}")

    access_token = result["access_token"]
    refresh_token = result.get("refresh_token")

    async with httpx.AsyncClient() as client:
        userinfo_response = await client.get(
            MICROSOFT_GRAPH_ME_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        userinfo_response.raise_for_status()
        user_info = userinfo_response.json()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_in": result.get("expires_in"),
        "scope": " ".join(MICROSOFT_SCOPES),
        "email": user_info.get("mail") or user_info.get("userPrincipalName", ""),
        "name": user_info.get("displayName", ""),
    }


async def refresh_microsoft_token(refresh_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            MICROSOFT_TOKEN_URL,
            data={
                "client_id": settings.MICROSOFT_CLIENT_ID,
                "client_secret": settings.MICROSOFT_CLIENT_SECRET,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
                "scope": " ".join(MICROSOFT_SCOPES),
            },
        )
        response.raise_for_status()
        return response.json()
