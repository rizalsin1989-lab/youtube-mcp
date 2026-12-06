import asyncio
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from server import main as generate_hanuman_short

VIDEO_PATH = Path("output/hanuman_katha_short.mp4")
REQUIRED = (
    "YOUTUBE_CLIENT_ID",
    "YOUTUBE_CLIENT_SECRET",
    "YOUTUBE_REFRESH_TOKEN",
)

async def main():
    missing = [key for key in REQUIRED if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing GitHub Actions secrets: " + ", ".join(missing))

    print("VIDEO_GENERATION_START")
    await generate_hanuman_short()

    if not VIDEO_PATH.is_file() or VIDEO_PATH.stat().st_size == 0:
        raise RuntimeError(f"Video generation did not create {VIDEO_PATH}")

    print(f"VIDEO_READY: {VIDEO_PATH} ({VIDEO_PATH.stat().st_size} bytes)")

    credentials = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    credentials.refresh(Request())
    if not credentials.valid:
        raise RuntimeError("Google OAuth access token is not valid.")

    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)

    metadata = {
        "snippet": {
            "title": "हनुमान जी को बजरंगबली क्यों कहा जाता है? | Hanuman Katha #Shorts",
            "description": (
                "हनुमान जी की शक्ति, भक्ति और साहस की प्रेरक पौराणिक कथा।\n"
                "ऐसी ही हिंदी पौराणिक कथाओं के लिए चैनल को Subscribe करें।\n\n"
                "#Hanuman #HanumanKatha #HindiStories #Shorts"
            ),
            "tags": ["Hanuman", "Hanuman Katha", "Hindi Mythology", "Hindi Stories", "Shorts"],
            "categoryId": "22",
        },
        "status": {
            "privacyStatus": os.getenv("YOUTUBE_PRIVACY_STATUS", "public"),
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(VIDEO_PATH),
        mimetype="video/mp4",
        chunksize=8 * 1024 * 1024,
        resumable=True,
    )

    print("YOUTUBE_UPLOAD_START")
    request = youtube.videos().insert(
        part="snippet,status",
        body=metadata,
        media_body=media,
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"UPLOAD_PROGRESS: {int(status.progress() * 100)}%")

    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube API returned no video ID.")

    print("UPLOAD_SUCCESS")
    print("YOUTUBE_VIDEO_ID=" + video_id)
    print("YOUTUBE_VIDEO_URL=https://www.youtube.com/watch?v=" + video_id)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        # Do not print credential values or raw token responses into Actions logs.
        print("UPLOAD_FAILED: " + type(exc).__name__ + ": " + str(exc)[:500])
        sys.exit(1)
