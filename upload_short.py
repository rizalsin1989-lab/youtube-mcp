import asyncio
import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from server import main as generate_hanuman_short

VIDEO_PATH = "output/hanuman_katha_short.mp4"

async def main():
    # Generate the Hindi mythology Short first.
    await generate_hanuman_short()

    required = (
        "YOUTUBE_CLIENT_ID",
        "YOUTUBE_CLIENT_SECRET",
        "YOUTUBE_REFRESH_TOKEN",
    )
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Missing GitHub Actions secrets: " + ", ".join(missing)
        )

    credentials = Credentials(
        None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )

    youtube = build("youtube", "v3", credentials=credentials)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": "हनुमान जी की अद्भुत कथा | Hanuman Katha #Shorts",
                "description": (
                    "हनुमान जी की शक्ति, भक्ति और साहस की प्रेरक पौराणिक कथा।\n"
                    "ऐसी ही हिंदी पौराणिक कथाओं के लिए Subscribe करें।\n\n"
                    "#Hanuman #HanumanKatha #HindiStories #Shorts"
                ),
                "tags": ["Hanuman", "Hanuman Katha", "Hindi Mythology", "Shorts"],
                "categoryId": "22",
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=MediaFileUpload(
            VIDEO_PATH,
            mimetype="video/mp4",
            resumable=True,
        ),
    )

    result = request.execute()
    print("UPLOAD_SUCCESS video_id=" + result.get("id", "unknown"))

if __name__ == "__main__":
    asyncio.run(main())
