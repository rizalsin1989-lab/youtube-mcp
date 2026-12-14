import asyncio
import json
import os
import subprocess

import edge_tts
from PIL import Image, ImageDraw, ImageFont

from topics import get_topic

OUT = "output"
WORK = "work"
VOICES = {"male": "hi-IN-MadhurNeural", "female": "hi-IN-SwaraNeural"}
W, H = 1080, 1920
NAVY, DEEP = (8, 18, 48), (2, 6, 20)
CYAN, WHITE = (0, 220, 255), (255, 255, 255)
HINDI = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def wrap(draw, text, font, max_width):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if line and draw.textlength(test, font=font) > max_width:
            lines.append(line)
            line = word
        else:
            line = test
    return lines + [line]


def make_slide(text, index, total, path):
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):  # dark blue gradient
        draw.line(
            (0, y, W, y),
            fill=tuple(int(a + (b - a) * y / H) for a, b in zip(NAVY, DEEP)),
        )

    draw.text((W / 2, 200), "KNOWLEDGE REELS",
              font=ImageFont.truetype(LATIN, 46), fill=CYAN, anchor="mm")
    draw.line((340, 260, 740, 260), fill=CYAN, width=5)

    font = ImageFont.truetype(HINDI, 76)
    lines = wrap(draw, text, font, 860)
    step = 130
    top = 900 - step * (len(lines) - 1) / 2
    draw.rounded_rectangle(
        (60, top - 120, W - 60, top + step * (len(lines) - 1) + 120),
        radius=40, fill=(12, 30, 72), outline=CYAN, width=4)
    for i, line in enumerate(lines):
        draw.text((W / 2, top + i * step), line, font=font,
                  fill=WHITE, anchor="mm")

    # progress bar
    draw.rounded_rectangle((90, 1640, 990, 1660), radius=10, fill=(30, 50, 90))
    draw.rounded_rectangle((90, 1640, 90 + 900 * (index + 1) / total, 1660),
                           radius=10, fill=CYAN)
    img.save(path)


def duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", path]))


async def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)

    topic = get_topic(os.getenv("TOPIC", "auto"),
                      int(os.getenv("GITHUB_RUN_NUMBER", "0")))
    voice = VOICES[os.getenv("VOICE") or "male"]
    slides = topic["slides"]

    # One clip per sentence, so the text on screen always matches the voice.
    clips = []
    for i, text in enumerate(slides):
        audio = f"{WORK}/voice_{i}.mp3"
        image = f"{WORK}/slide_{i}.png"
        clip = f"{WORK}/clip_{i}.mp4"
        await edge_tts.Communicate(text, voice, rate="-5%").save(audio)
        make_slide(text, i, len(slides), image)
        seconds = duration(audio) + 0.25
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", image,
            "-i", audio, "-af", "apad", "-t", f"{seconds:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", clip,
        ], check=True)
        clips.append(clip)

    with open(f"{WORK}/clips.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(c)}'\n" for c in clips)
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-i", f"{WORK}/clips.txt",
        "-c", "copy", "-movflags", "+faststart", f"{OUT}/short.mp4",
    ], check=True)

    with open(f"{OUT}/meta.json", "w", encoding="utf-8") as f:
        json.dump(topic, f, ensure_ascii=False, indent=2)
    print("VIDEO READY:", topic["id"], duration(f"{OUT}/short.mp4"), "seconds")


if __name__ == "__main__":
    asyncio.run(main())
