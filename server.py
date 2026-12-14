import asyncio
import json
import math
import os
import subprocess

import edge_tts
from PIL import Image, ImageDraw, ImageFont

from topics import get_topic

OUT = "output"
WORK = "work"
VOICES = {"male": "hi-IN-MadhurNeural", "female": "hi-IN-SwaraNeural"}
W, H = 1080, 1920
HINDI = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required font not found: {path}")
    return ImageFont.truetype(path, size)


def wrap(draw, text, face, max_width):
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and draw.textlength(candidate, font=face) > max_width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + ([line] if line else [])


def make_cinematic_frame(text, index, total, path, title):
    """Create a polished 9:16 cinematic motion-graphics frame; no paid image API."""
    img = Image.new("RGB", (W, H))
    px = img.load()

    # Deep blue-to-black gradient with a warm cinematic glow.
    for y in range(H):
        for x in range(W):
            glow = max(0.0, 1.0 - math.sqrt(((x - 820) / 760) ** 2 + ((y - 520) / 900) ** 2))
            glow2 = max(0.0, 1.0 - math.sqrt(((x - 180) / 900) ** 2 + ((y - 1450) / 850) ** 2))
            t = y / H
            px[x, y] = (
                int(4 + 12 * (1 - t) + 28 * glow + 18 * glow2),
                int(8 + 18 * (1 - t) + 20 * glow),
                int(24 + 32 * (1 - t) + 38 * glow),
            )

    draw = ImageDraw.Draw(img, "RGBA")

    # Film-style framing, soft light streaks and graphic rings.
    draw.rectangle((0, 0, W, 76), fill=(0, 0, 0, 170))
    draw.rectangle((0, H - 76, W, H), fill=(0, 0, 0, 170))
    draw.ellipse((690, 210, 1190, 710), outline=(255, 184, 82, 90), width=5)
    draw.ellipse((760, 280, 1120, 640), outline=(55, 210, 255, 70), width=3)
    draw.line((70, 430, 1010, 300), fill=(255, 190, 95, 38), width=3)
    draw.line((40, 1510, 1040, 1650), fill=(40, 210, 255, 34), width=4)

    draw.text((W / 2, 160), "KNOWLEDGE REELS",
              font=font(LATIN, 44), fill=(80, 225, 255, 255), anchor="mm")
    draw.text((W / 2, 235), "CINEMATIC KNOWLEDGE",
              font=font(LATIN, 22), fill=(255, 204, 130, 230), anchor="mm")
    draw.rounded_rectangle((80, 320, 1000, 370), radius=24,
                           fill=(255, 255, 255, 18),
                           outline=(255, 255, 255, 55), width=2)
    draw.text((W / 2, 345), f"EPISODE  {index + 1:02d}  /  {total:02d}",
              font=font(LATIN, 21), fill=(235, 241, 255, 235), anchor="mm")

    face = font(HINDI, 74 if len(text) < 65 else 64)
    lines = wrap(draw, text, face, 850)
    step = 126 if len(lines) <= 3 else 108
    top = 930 - step * (len(lines) - 1) / 2
    box_bottom = top + step * (len(lines) - 1) + 125
    draw.rounded_rectangle((62, top - 125, 1018, box_bottom),
                           radius=42, fill=(3, 12, 32, 205),
                           outline=(73, 214, 255, 210), width=4)
    draw.rounded_rectangle((82, top - 105, 96, box_bottom - 20),
                           radius=7, fill=(255, 184, 82, 255))
    for line_no, line in enumerate(lines):
        draw.text((W / 2 + 3, top + line_no * step + 4), line,
                  font=face, fill=(0, 0, 0, 180), anchor="mm", stroke_width=2)
        draw.text((W / 2, top + line_no * step), line,
                  font=face, fill=(255, 255, 255, 255), anchor="mm",
                  stroke_width=1, stroke_fill=(20, 45, 80, 255))

    draw.text((W / 2, 1515), title[:54],
              font=font(HINDI, 30), fill=(255, 213, 145, 245), anchor="mm")
    draw.rounded_rectangle((90, 1660, 990, 1680), radius=10,
                           fill=(255, 255, 255, 38))
    progress = 900 * (index + 1) / total
    draw.rounded_rectangle((90, 1660, 90 + progress, 1680), radius=10,
                           fill=(48, 213, 255, 255))
    draw.text((W / 2, 1760), "सीखिए • जानिए • आगे बढ़िए",
              font=font(HINDI, 34), fill=(225, 235, 255, 230), anchor="mm")
    img.save(path, quality=95)


def duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", path
    ]))


async def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)

    topic = get_topic(os.getenv("TOPIC", "auto"),
                      int(os.getenv("GITHUB_RUN_NUMBER", "0")))
    voice = VOICES.get(os.getenv("VOICE", "male"), VOICES["male"])
    slides = topic["slides"]
    clips = []

    for i, text in enumerate(slides):
        audio = f"{WORK}/voice_{i}.mp3"
        image = f"{WORK}/scene_{i}.png"
        clip = f"{WORK}/clip_{i}.mp4"

        await edge_tts.Communicate(text, voice, rate="-5%", volume="+0%").save(audio)
        make_cinematic_frame(text, i, len(slides), image, topic["title"])
        seconds = duration(audio) + 0.35

        # Slow push-in camera motion gives each designed scene movement.
        fade_out = max(0.4, seconds - 0.35)
        video_filter = (
            "zoompan=z='min(zoom+0.00055,1.065)':"
            "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30,"
            "eq=contrast=1.10:saturation=1.16:gamma=0.98,"
            "vignette=PI/5,noise=alls=2:allf=t,"
            "fade=t=in:st=0:d=0.30,"
            f"fade=t=out:st={fade_out:.3f}:d=0.35,"
            "format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", image,
            "-i", audio, "-vf", video_filter,
            "-af", f"afade=t=in:st=0:d=0.12,afade=t=out:st={max(0.1, seconds-0.20):.3f}:d=0.18,apad",
            "-t", f"{seconds:.3f}", "-r", "30",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-shortest", clip
        ], check=True)
        clips.append(clip)

    with open(f"{WORK}/clips.txt", "w", encoding="utf-8") as handle:
        handle.writelines(
            f"file '{os.path.basename(clip)}'\n" for clip in clips
        )

    # Join scenes without re-encoding; narration remains clear and uninterrupted.
    silent_join = f"{WORK}/joined.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", f"{WORK}/clips.txt", "-c", "copy", silent_join
    ], check=True)

    final_video = f"{OUT}/short.mp4"
    music = os.getenv("BACKGROUND_MUSIC", "")
    if music and os.path.isfile(music):
        # Use only a music file supplied by the repository owner.
        subprocess.run([
            "ffmpeg", "-y", "-i", silent_join, "-stream_loop", "-1", "-i", music,
            "-filter_complex",
            "[1:a]volume=0.10,afade=t=in:st=0:d=1.2[music];"
            "[0:a][music]amix=inputs=2:duration=first:dropout_transition=2:weights=1 0.18[a]",
            "-map", "0:v:0", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            final_video
        ], check=True)
    else:
        subprocess.run([
            "ffmpeg", "-y", "-i", silent_join, "-c", "copy",
            "-movflags", "+faststart", final_video
        ], check=True)

    # Fail the workflow if the render is empty, malformed, or outside Shorts format.
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name",
        "-of", "json", final_video
    ], text=True)
    video_info = json.loads(probe)["streams"][0]
    if video_info.get("width") != W or video_info.get("height") != H:
        raise RuntimeError(f"Unexpected video dimensions: {video_info}")
    if video_info.get("codec_name") != "h264":
        raise RuntimeError(f"Expected H.264 output, got: {video_info}")
    if duration(final_video) < 10:
        raise RuntimeError("Rendered video is unexpectedly short.")

    with open(f"{OUT}/meta.json", "w", encoding="utf-8") as handle:
        json.dump(topic, handle, ensure_ascii=False, indent=2)

    print("REVIEW VIDEO READY:", topic["id"], duration(final_video), "seconds")
    print("No YouTube upload is performed. Review the MP4 artifact before publishing.")


if __name__ == "__main__":
    asyncio.run(main())
