import asyncio
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUT = Path("output")
OUT.mkdir(exist_ok=True)
W, H = 1080, 1920
BG = (7, 15, 35)
WHITE = (248, 250, 252)
CYAN = (56, 189, 248)
GOLD = (250, 204, 21)
MUTED = (190, 205, 225)

FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
font_path = next((p for p in FONT_PATHS if os.path.exists(p)), None)
if not font_path:
    raise RuntimeError("Hindi font not found. Install fonts-noto-core.")

def font(size):
    return ImageFont.truetype(font_path, size=size)

def wrap(text, fnt, max_width):
    draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

def card(path, heading, body_lines, footer, answer=False):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # Layered geometric background gives depth without external images or paid assets.
    for x in range(-500, W + 500, 150):
        d.line((x, 0, x + 700, H), fill=(15, 32, 64), width=4)
    d.ellipse((650, 80, 1250, 680), outline=(20, 60, 100), width=10)
    d.ellipse((-250, 1250, 350, 1850), outline=(20, 60, 100), width=10)
    border = GOLD if answer else CYAN
    d.rounded_rectangle((48, 72, W - 48, H - 72), radius=52, outline=border, width=6)
    d.text((W // 2, 190), "KNOWLEDGE REELS", font=font(54), fill=CYAN, anchor="mm")
    d.rounded_rectangle((110, 315, W - 110, 480), radius=38, fill=(20, 42, 75))
    d.text((W // 2, 397), heading, font=font(60), fill=GOLD if answer else WHITE, anchor="mm")

    y = 620
    for line in body_lines:
        f = font(64 if len(line) < 22 else 52)
        for ln in wrap(line, f, 820):
            d.text((W // 2, y), ln, font=f, fill=WHITE, anchor="mm",
                   stroke_width=1, stroke_fill=(7, 15, 35))
            y += 112
        y += 24

    d.rounded_rectangle((130, H - 390, W - 130, H - 300), radius=24, fill=(20, 42, 75))
    d.text((W // 2, H - 345), footer, font=font(40), fill=MUTED, anchor="mm")
    d.text((W // 2, H - 205), "सीखें • सोचें • आगे बढ़ें", font=font(38), fill=CYAN, anchor="mm")
    im.save(path)

QUESTIONS = [
    ("मानव शरीर में सबसे बड़ी ग्रंथि कौन-सी है?", ["A. अग्न्याशय", "B. यकृत", "C. थायरॉइड", "D. पिट्यूटरी"], "B. यकृत"),
    ("पौधे अपना भोजन किस प्रक्रिया से बनाते हैं?", ["A. श्वसन", "B. वाष्पोत्सर्जन", "C. प्रकाश संश्लेषण", "D. पाचन"], "C. प्रकाश संश्लेषण"),
    ("भारत का संविधान कब लागू हुआ?", ["A. 15 अगस्त 1947", "B. 26 जनवरी 1950", "C. 26 नवंबर 1949", "D. 2 अक्टूबर 1950"], "B. 26 जनवरी 1950"),
    ("सौरमंडल का सबसे बड़ा ग्रह कौन-सा है?", ["A. पृथ्वी", "B. शनि", "C. बृहस्पति", "D. मंगल"], "C. बृहस्पति"),
    ("पानी का रासायनिक सूत्र क्या है?", ["A. CO2", "B. O2", "C. H2O", "D. NaCl"], "C. H2O"),
]

async def make_voice(text, path):
    # Natural Indian Hindi female neural voice.
    communicate = edge_tts.Communicate(text, "hi-IN-SwaraNeural", rate="+0%")
    await communicate.save(str(path))

def run(cmd):
    result = subprocess.run(
        cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True
    )
    if result.returncode:
        print("FFmpeg error:", result.stderr[-8000:])
        result.check_returncode()

def make_clip(image_path, audio_path, output_path, pad_question=False):
    # Gentle moving zoom + a very quiet, original synthesized music bed.
    voice_filter = "apad=pad_dur=4,volume=1.0" if pad_question else "volume=1.0"
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-framerate", "30", "-i", str(image_path),
        "-i", str(audio_path),
        "-f", "lavfi", "-i", "sine=frequency=196:sample_rate=44100",
        "-filter_complex",
        "[0:v]zoompan=z='min(zoom+0.00035,1.06)':"
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        "d=1:s=1080x1920:fps=30,format=yuv420p[v];"
        f"[1:a]{voice_filter}[voice];"
        "[2:a]volume=0.025,lowpass=f=600[music];"
        "[voice][music]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-movflags", "+faststart", str(output_path),
    ]
    run(cmd)

async def main():
    segments = []
    for i, (question, options, answer) in enumerate(QUESTIONS, 1):
        q_img, a_img = OUT / f"q{i}.png", OUT / f"a{i}.png"
        q_audio, a_audio = OUT / f"q{i}.mp3", OUT / f"a{i}.mp3"
        q_video, a_video = OUT / f"q{i}.mp4", OUT / f"a{i}.mp4"

        card(q_img, f"प्रश्न {i}/5", [question] + options, "4 सेकंड में जवाब सोचिए")
        card(a_img, f"सही उत्तर {i}/5", [answer], "अपना ज्ञान जाँचिए", answer=True)

        await make_voice(
            f"प्रश्न नंबर {i}. {question} विकल्प हैं। " +
            "। ".join(options) + "। चार सेकंड में जवाब सोचिए।",
            q_audio,
        )
        await make_voice(f"सही उत्तर है {answer}।", a_audio)

        make_clip(q_img, q_audio, q_video, pad_question=True)
        make_clip(a_img, a_audio, a_video, pad_question=False)
        segments.extend([q_video, a_video])

    concat = OUT / "concat.txt"
    concat.write_text(
        "\n".join(f"file '{p.resolve()}'" for p in segments) + "\n",
        encoding="utf-8",
    )
    final = OUT / "Knowledge-Reels-GK-Quiz.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    print(f"VIDEO_READY: {final}")

if __name__ == "__main__":
    asyncio.run(main())
