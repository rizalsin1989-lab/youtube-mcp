
import asyncio
import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUT = "output"
os.makedirs(OUT, exist_ok=True)

VOICE = "hi-IN-MadhurNeural"

slides = [
    "क्या आप जानते हैं? हनुमान जी को बजरंगबली क्यों कहा जाता है?",
    "पौराणिक कथा के अनुसार, हनुमान जी का शरीर वज्र के समान शक्तिशाली था।",
    "इसीलिए उन्हें बजरंगबली कहा गया। बजरंग का अर्थ है वज्र जैसा शरीर।",
    "बचपन में हनुमान जी ने सूर्य को मीठा फल समझकर निगलने की कोशिश की थी।",
    "उनकी शक्ति, भक्ति और साहस आज भी करोड़ों लोगों को प्रेरणा देते हैं।",
    "जय बजरंगबली! ऐसी ही कथाओं के लिए चैनल को सब्सक्राइब करें।"
]

narration = " ".join(slides)

async def make_voice():
    communicate = edge_tts.Communicate(
        narration, VOICE, rate="-5%"
    )
    await communicate.save(f"{OUT}/voice.mp3")

def make_slides():
    font_path = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"
    if not os.path.exists(font_path):
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    font = ImageFont.truetype(font_path,  sixty := 60)
    small = ImageFont.truetype(font_path, 32)

    for i, text in enumerate(slides):
        img = Image.new("RGB", (1080, 1920), (20, 12, 48))
        draw = ImageDraw.Draw(img)

        draw.rectangle((35, 35, 1045, 1885), outline=(240, 180, 60), width=5)
        draw.text((540, 220), "॥ जय श्री राम ॥", font=small,
                  fill=(255, 210, 100), anchor="mm")

        lines = textwrap.wrap(text, width=19)
        y = 760 - len(lines) * 45

        for line in lines:
            draw.text((540, y), line, font=font,
                      fill=(255, 245, 210), anchor="mm",
                      align="center", stroke_width=1,
                      stroke_fill=(80, 30, 10))
            y += 105

        draw.text((540, 1700), f"हनुमान कथा  |  {i+1}/6",
                  font=small, fill=(255, 210, 100), anchor="mm")

        img.save(f"{OUT}/slide_{i:02d}.png")

def make_video():
    voice = f"{OUT}/voice.mp3"
    total = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", voice
    ]))

    # Each slide stays on screen in proportion to its text length.
    chars = sum(len(text) for text in slides)
    with open(f"{OUT}/slides.txt", "w") as f:
        for i, text in enumerate(slides):
            f.write(f"file 'slide_{i:02d}.png'\n")
            f.write(f"duration {total * len(text) / chars:.3f}\n")
        f.write(f"file 'slide_{len(slides) - 1:02d}.png'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-i", f"{OUT}/slides.txt",
        "-i", voice,
        "-vf", "fps=30,format=yuv420p",
        "-c:v", "libx264", "-c:a", "aac",
        "-t", f"{total:.3f}", "-movflags", "+faststart",
        f"{OUT}/hanuman_katha_short.mp4"
    ], check=True)

async def main():
    await make_voice()
    make_slides()
    make_video()
    print("VIDEO READY:", f"{OUT}/hanuman_katha_short.mp4")

if __name__ == "__main__":
    asyncio.run(main())
