"""Fail-fast technical QC for Knowledge Reels preview renders."""
import json
import os
import subprocess
from pathlib import Path

VIDEO = Path(os.getenv("VIDEO_PATH", "output/short.mp4"))
META = Path("output/meta.json")


def probe(path: Path) -> dict:
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path)
    ], text=True)
    return json.loads(raw)


def main() -> None:
    if not VIDEO.is_file() or VIDEO.stat().st_size < 50_000:
        raise SystemExit(f"QC_FAIL: video missing or suspiciously small: {VIDEO}")

    info = probe(VIDEO)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video:
        raise SystemExit("QC_FAIL: no video stream")
    if not audio:
        raise SystemExit("QC_FAIL: no audio stream")
    if (video.get("width"), video.get("height")) != (1080, 1920):
        raise SystemExit(f"QC_FAIL: expected 1080x1920, got {video.get('width')}x{video.get('height')}")
    if video.get("codec_name") != "h264":
        raise SystemExit(f"QC_FAIL: expected H.264, got {video.get('codec_name')}")
    if audio.get("codec_name") != "aac":
        raise SystemExit(f"QC_FAIL: expected AAC, got {audio.get('codec_name')}")
    duration = float(info.get("format", {}).get("duration", 0))
    if not 10 <= duration <= 180:
        raise SystemExit(f"QC_FAIL: unexpected duration {duration:.2f}s")

    if not META.is_file():
        raise SystemExit("QC_FAIL: output/meta.json missing")
    meta = json.loads(META.read_text(encoding="utf-8"))
    for key in ("title", "description", "tags"):
        if key not in meta:
            raise SystemExit(f"QC_FAIL: metadata missing {key}")

    print(f"QC_PASS: {VIDEO} | {duration:.2f}s | 1080x1920 | H.264 + AAC")
    print("QC_PASS: metadata title/description/tags present")


if __name__ == "__main__":
    main()
