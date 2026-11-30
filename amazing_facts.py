import os
import asyncio
import subprocess
from PIL import Image, ImageDraw, ImageFont
import edge_tts
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

FACTS = [
    ("ऑक्टोपस के तीन दिल होते हैं।", "दो दिल गलफड़ों तक खून पहुँचाते हैं और तीसरा शरीर में।"),
    ("शुक्र ग्रह पर एक दिन उसके एक साल से लंबा होता है।", "शुक्र अपनी धुरी पर बहुत धीरे घूमता है।"),
    ("तितलियाँ अपने पैरों से स्वाद महसूस करती हैं।", "इससे वे खाने वाले पौधों को पहचानती हैं।"),
    ("शार्क पेड़ों से भी पुरानी हैं।", "शार्क के पूर्वज करोड़ों साल पहले मौजूद थे।"),
    ("अंतरिक्ष में आवाज नहीं फैलती।", "क्योंकि आवाज को चलने के लिए माध्यम चाहिए।"),
    ("शहद बहुत लंबे समय तक खराब नहीं होता।", "इसे सही तरीके से बंद करके रखना जरूरी है।"),
    ("चींटियाँ अपने वजन से कई गुना भार उठा सकती हैं।", "उनकी ताकत उनके छोटे शरीर के अनुपात में बहुत अधिक है।"),
    ("बिजली की चमक बहुत गर्म होती है।", "इसका तापमान सूरज की सतह से भी अधिक हो सकता है।"),
    ("मानव दिल दिन में लगभग एक लाख बार धड़कता है।", "यह संख्या व्यक्ति की गतिविधि के अनुसार बदलती है।"),
    ("ऑक्टोपस के खून का रंग नीला होता है।", "उसके खून में कॉपर वाला हीमोसाइनिन होता है।")
]

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def make_video_image(headline):
    image = Image.new("RGB", (1080, 1920), (15, 25, 55))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (55, 100, 1025, 1820),
        radius=45,
        fill=(30, 48, 85),
        outline=(255, 205, 80),
        width=6
    )

    draw.text(
        (540, 300),
        "आज का AMAZING FACT",
        font=get_font(65),
        fill=(255, 215, 90),
        anchor="mm"
    )

    font = get_font(75)
    words = headline.split()
    lines = []
    line = ""

    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] < 800:
            line = test
        else:
            lines.append(line)
            line = word

    if line:
        lines.append(line)

    y = 800
    for line in lines:
        draw.text(
            (540, y),
            line,
            font=font,
            fill="white",
            anchor="mm"
        )
        y += 115

    draw.text(
        (540, 1550),
        "ऐसे Facts के लिए Subscribe करें",
        font=get_font(42),
        fill=(255, 220, 120),
        anchor="mm"
    )

    os.makedirs("output", exist_ok=True)
    image.save("output/short.png")

async def main():
    import datetime

    index = datetime.datetime.now(
        datetime.timezone.utc
    ).hour % len(FACTS)

    headline, detail = FACTS[index]
    narration = headline + " " + detail

    os.makedirs("output", exist_ok=True)

    voice = edge_tts.Communicate(
        narration,
        "hi-IN-SwaraNeural"
    )
    await voice.save("output/voice.mp3")

    make_video_image(headline)

    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", "output/short.png",
        "-i", "output/voice.mp3",
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        "-r", "30",
        "output/amazing_facts_short.mp4"
    ], check=True)

    required = [
        "YOUTUBE_CLIENT_ID",
        "YOUTUBE_CLIENT_SECRET",
        "YOUTUBE_REFRESH_TOKEN"
    ]

    for key in required:
        if not os.getenv(key):
            raise Exception("GitHub Secret missing: " + key)

    credentials = Credentials(
        None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )

    youtube = build(
        "youtube",
        "v3",
        credentials=credentials
    )

    body = {
        "snippet": {
            "title": "Amazing Facts Hindi #Shorts",
            "description": narration + "\n\n#AmazingFacts #HindiFacts #Shorts",
            "tags": ["Amazing Facts", "Hindi Facts", "Shorts"],
            "categoryId": "27"
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        "output/amazing_facts_short.mp4",
        mimetype="video/mp4",
        resumable=True
    )

    youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    ).execute()

    print("YouTube Short uploaded successfully!")

if __name__ == "__main__":
    asyncio.run(main())
