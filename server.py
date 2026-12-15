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


def render_train_footage_clip(source, audio, sfx, output, seconds):
    """Use the freely licensed archival Eurostar tunnel clip with a cinematic vertical treatment."""
    fade_out = max(0.4, seconds - 0.35)
    graph = (
        "[0:v]fps=30,split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,boxblur=24:8,eq=brightness=-0.12:saturation=1.22[bg2];"
        "[fg]scale=1000:750:force_original_aspect_ratio=decrease,setsar=1[fg2];"
        "[bg2][fg2]overlay=(W-w)/2:(H-h)/2,"
        "eq=contrast=1.16:saturation=1.20,vignette=PI/5,"
        "drawbox=x=0:y=0:w=iw:h=170:color=black@0.58:t=fill,"
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        "text='EUROSTAR  |  CHANNEL TUNNEL':fontcolor=white:fontsize=34:"
        "x=(w-text_w)/2:y=66,"
        "drawbox=x=0:y=ih-210:w=iw:h=210:color=black@0.58:t=fill,"
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        "text='ARCHIVAL FOOTAGE  •  ILLUSTRATIVE CONTEXT':"
        "fontcolor=white:fontsize=24:x=(w-text_w)/2:y=h-132,"
        f"fade=t=in:st=0:d=0.30,fade=t=out:st={fade_out:.3f}:d=0.35,"
        "format=yuv420p[v];"
        f"[2:a]volume=0.22[sfx];[1:a]afade=t=in:st=0:d=0.12,"
        f"afade=t=out:st={max(0.1, seconds-0.20):.3f}:d=0.18[voice];"
        "[voice][sfx]amix=inputs=2:duration=first:dropout_transition=0:"
        "weights=1 0.30[a]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", source,
        "-i", audio, "-i", sfx, "-filter_complex", graph,
        "-map", "[v]", "-map", "[a]", "-t", f"{seconds:.3f}",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-ac", "2", "-shortest", output
    ], check=True)


def duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", path
    ]))


def create_scene_sfx(path, seconds, kind):
    """Generate original, royalty-free sound accents locally with FFmpeg."""
    seconds = max(0.8, seconds)
    if kind == "rumble":
        source = f"anoisesrc=color=pink:sample_rate=48000:duration={seconds:.3f}"
        filt = "lowpass=f=190,volume=0.24,afade=t=in:st=0:d=0.25"
    elif kind == "metal":
        source = f"sine=frequency=420:sample_rate=48000:duration={seconds:.3f}"
        filt = "lowpass=f=900,volume=0.10,afade=t=in:st=0:d=0.03,afade=t=out:st=0.25:d=0.55"
    else:
        source = f"anoisesrc=color=white:sample_rate=48000:duration={seconds:.3f}"
        filt = "highpass=f=650,lowpass=f=7000,volume=0.075,afade=t=in:st=0:d=0.18,afade=t=out:st=0.35:d=0.55"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", source,
        "-af", filt, "-t", f"{seconds:.3f}", "-ar", "48000", path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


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
        sfx = f"{WORK}/sfx_{i}.wav"
        sfx_kind = "rumble" if i in (1, 2) else ("metal" if i == 4 else "whoosh")
        create_scene_sfx(sfx, seconds, sfx_kind)

        # Real archival Eurostar footage for the two railway-tunnel scenes.
        stock_clip = "assets/eurostar_tunnel.ogv"
        if i in (1, 2) and os.path.exists(stock_clip):
            render_train_footage_clip(stock_clip, audio, sfx, clip, seconds)
            clips.append(clip)
            continue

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
            "-i", audio, "-i", sfx, "-vf", video_filter,
            "-filter_complex",
            f"[2:a]volume=0.22[sfx];[1:a]afade=t=in:st=0:d=0.12,afade=t=out:st={max(0.1, seconds-0.20):.3f}:d=0.18[voice];[voice][sfx]amix=inputs=2:duration=first:dropout_transition=0:weights=1 0.30[a]",
            "-map", "0:v:0", "-map", "[a]",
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
    # Original ambient cinematic bed: synthesized locally, no copyrighted track.
    total_seconds = duration(silent_join)
    music_a = f"{WORK}/music_a.wav"
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency=110:sample_rate=48000:duration={total_seconds:.3f}",
        "-f", "lavfi", "-i", f"sine=frequency=164.81:sample_rate=48000:duration={total_seconds:.3f}",
        "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=48000:duration={total_seconds:.3f}",
        "-filter_complex",
        "[0:a]volume=0.030[a0];[1:a]volume=0.020[a1];[2:a]volume=0.012[a2];"
        "[a0][a1][a2]amix=inputs=3:normalize=0,lowpass=f=650,"
        "tremolo=f=0.12:d=0.18,afade=t=in:st=0:d=1.5,afade=t=out:st="
        f"{max(0.2,total_seconds-1.8):.3f}:d=1.5[music]",
        "-map", "[music]", "-ar", "48000", music_a
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([
        "ffmpeg", "-y", "-i", silent_join, "-i", music_a,
        "-filter_complex",
        "[1:a]volume=0.75[music];[0:a][music]amix=inputs=2:duration=first:dropout_transition=2:weights=1 0.16[a]",
        "-map", "0:v:0", "-map", "[a]", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        final_video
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

    with open(f"{OUT}/credits.txt", "w", encoding="utf-8") as handle:
        handle.write(
            "Archival tunnel footage: \"Tunnel sous la Manche Eurostar 01.ogv\" "
            "by Clicsouris, Wikimedia Commons.\n"
            "License: Creative Commons Attribution-ShareAlike 3.0 (CC BY-SA 3.0).\n"
            "Source: https://commons.wikimedia.org/wiki/File:Tunnel_sous_la_Manche_Eurostar_01.ogv\n"
            "The footage is archival/illustrative and is not a recording of the 2008 fire.\n"
        )

    print("REVIEW VIDEO READY:", topic["id"], duration(final_video), "seconds")
    print("No YouTube upload is performed. Review the MP4 artifact before publishing.")


if __name__ == "__main__":
    asyncio.run(main())
