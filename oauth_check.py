import os
import sys

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

NAMES = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")
missing = [name for name in NAMES if not os.getenv(name)]
if missing:
    print("OAUTH_SETUP_ERROR: Missing GitHub Actions secret(s): " + ", ".join(missing))
    sys.exit(2)

try:
    credentials = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    credentials.refresh(Request())
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    response = youtube.channels().list(part="snippet", mine=True).execute()
    channels = response.get("items", [])
    if not channels:
        raise RuntimeError("OAuth worked, but this Google account has no YouTube channel.")
    print("OAUTH_OK: connected to YouTube channel: " + channels[0]["snippet"]["title"])
except HttpError as exc:
    status = getattr(exc.resp, "status", "unknown")
    print(f"OAUTH_API_ERROR: YouTube API returned HTTP {status}. Check YouTube Data API v3 and channel access.")
    sys.exit(3)
except Exception as exc:
    message = str(exc)
    # Avoid printing credential values or token response bodies.
    if "invalid_grant" in message.lower():
        print("OAUTH_TOKEN_ERROR: Refresh token is invalid, expired, revoked, or belongs to a different OAuth client. Generate a fresh refresh token.")
    elif "invalid_client" in message.lower():
        print("OAUTH_CLIENT_ERROR: Client ID and Client Secret do not match the OAuth client that created this refresh token.")
    else:
        print("OAUTH_CHECK_FAILED: " + type(exc).__name__ + ". Check OAuth client, refresh token, consent screen, and YouTube Data API v3.")
    sys.exit(4)
