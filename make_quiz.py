import asyncio, os, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUT = Path("output")
OUT.mkdir(exist_ok=True)
W, H = 1080, 1920
BG = (9, 18, 42)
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
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if ImageDraw.Draw(Image.new("RGB", (1,1))).textbbox((0,0), test, font=fnt)[2] <= max_width:
            line = test
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def card(path, heading, body_lines, footer, answer=False):
    im = Image.new("RGB", (W,H), BG)
    d = ImageDraw.Draw(im)
    # subtle geometric background
    for x in range(-300, W+300, 180):
        d.line((x,0,x+600,H), fill=(18,35,67), width=3)
    d.rounded_rectangle((55,90,W-55,H-90), radius=48, outline=CYAN if not answer else GOLD, width=5)
    d.text((W//2,190), "KNOWLEDGE REELS", font=font(54), fill=CYAN, anchor="mm")
    d.rounded_rectangle((125,330,W-125,470), radius=35, fill=(20,42,75))
    d.text((W//2,400), heading, font=font(58), fill=GOLD if answer else WHITE, anchor="mm")
    y = 610
    for line in body_lines:
        f = font(64 if len(line)<22 else 52)
        lines = wrap(line, f, 820)
        for ln in lines:
            d.text((W//2,y), ln, font=f, fill=WHITE, anchor="mm")
            y += 105
        y += 25
    d.text((W//2,H-260), footer, font=font(42), fill=MUTED, anchor="mm")
    d.text((W//2,H-175), "सीखें • सोचें • आगे बढ़ें", font=font(36), fill=CYAN, anchor="mm")
    im.save(path)

QUESTIONS = [
    ("मानव शरीर में सबसे बड़ी ग्रंथि कौन-सी है?", ["A. अग्न्याशय", "B. यकृत", "C. थायरॉइड", "D. पिट्यूटरी"], "B. यकृत"),
    ("पौधे अपना भोजन किस प्रक्रिया से बनाते हैं?", ["A. श्वसन", "B. वाष्पोत्सर्जन", "C. प्रकाश संश्लेषण", "D. पाचन"], "C. प्रकाश संश्लेषण"),
    ("भारत का संविधान कब लागू हुआ?", ["A. 15 अगस्त 1947", "B. 26 जनवरी 1950", "C. 26 नवंबर 1949", "D. 2 अक्टूबर 1950"], "B. 26 जनवरी 1950"),
    ("सौरमंडल का सबसे बड़ा ग्रह कौन-सा है?", ["A. पृथ्वी", "B. शनि", "C. बृहस्पति", "D. मंगल"], "C. बृहस्पति"),
    ("पानी का रासायनिक सूत्र क्या है?", ["A. CO2", "B. O2", "C. H2O", "D. NaCl"], "C. H2O"),
]

async def make_voice(text, path):
    communicate = edge_tts.Communicate(text, "hi-IN-SwaraNeural", rate="+0%")
    await communicate.save(str(path))

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

async def main():
    segments = []
    for i, (question, options, answer) in enumerate(QUESTIONS, 1):
        q_img, a_img = OUT/f"q{i}.png", OUT/f"a{i}.png"
        q_audio, a_audio = OUT/f"q{i}.mp3", OUT/f"a{i}.mp3"
        q_video, a_video = OUT/f"q{i}.mp4", OUT/f"a{i}.mp4"
        card(q_img, f"प्रश्न {i}/5", [question] + options, "4 सेकंड में जवाब सोचिए")
        card(a_img, f"सही उत्तर {i}/5", [answer], "अपना ज्ञान जाँचिए", answer=True)
        await make_voice(f"प्रश्न नंबर {i}. {question} विकल्प हैं। " + "। ".join(options) + "। चार सेकंड में जवाब सोचिए।", q_audio)
        await make_voice(f"सही उत्तर है {answer}।", a_audio)
        run(["ffmpeg","-y","-loop","1","-framerate","30","-i",str(q_img),"-i",str(q_audio),
             "-af","apad=pad_dur=4","-c:v","libx264","-tune","stillimage","-c:a","aac",
             "-b:a","128k","-pix_fmt","yuv420p","-shortest",str(q_video)])
        run(["ffmpeg","-y","-loop","1","-framerate","30","-i",str(a_img),"-i",str(a_audio),
             "-c:v","libx264","-tune","stillimage","-c:a","aac","-b:a","128k",
             "-pix_fmt","yuv420p","-shortest",str(a_video)])
        segments.extend([q_video, a_video])
    concat = OUT/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in segments), encoding="utf-8")
    final = OUT/"Knowledge-Reels-GK-Quiz.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(final)])
    print(f"VIDEO_READY: {final}")

if __name__ == "__main__":
    asyncio.run(main())
