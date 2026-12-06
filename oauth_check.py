import os
import sys

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

REQUIRED = (
    "YOUTUBE_CLIENT_ID",
    "YOUTUBE_CLIENT_SECRET",
    "YOUTUBE_REFRESH_TOKEN",
)

missing = [key for key in REQUIRED if not os.getenv(key)]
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

    if not credentials.valid or not credentials.token:
        raise RuntimeError("Google did not return a valid access token.")

    granted = credentials.granted_scopes or []
    upload_scope = "https://www.googleapis.com/auth/youtube.upload"
    if granted and upload_scope not in granted:
        print("OAUTH_SCOPE_ERROR: Refresh token does not include youtube.upload permission.")
        print("Reconnect OAuth and grant YouTube upload access, then update YOUTUBE_REFRESH_TOKEN.")
        sys.exit(5)

    print("OAUTH_OK: Google refresh token accepted; access token created.")
    print("Next step will verify YouTube upload permission by uploading the Short.")
except Exception as exc:
    message = str(exc).lower()
    if "invalid_grant" in message:
        print("OAUTH_TOKEN_ERROR: Refresh token is invalid, expired, revoked, or belongs to another OAuth client.")
        print("Generate a fresh refresh token using the same Client ID and Client Secret.")
    elif "invalid_client" in message:
        print("OAUTH_CLIENT_ERROR: Client ID and Client Secret do not match the OAuth client.")
    else:
        print("OAUTH_CHECK_FAILED: " + type(exc).__name__ + ". Check OAuth credentials and consent-screen setup.")
    sys.exit(4)
