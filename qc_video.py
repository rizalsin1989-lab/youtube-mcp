"""Fail-fast technical QC for Knowledge Reels preview renders."""
import json
import os
import subprocess
import sys
from pathlib import Path

VIDEO = Path(os.getenv("VIDEO_PATH", "output/short.mp4"))
META = VIDEO.parent / "meta.json"


def fail(message: str) -> None:
    raise SystemExit(f"QC_FAIL: {message}")


def probe(path: Path) -> dict:
    try:
        raw = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_streams", "-show_format",
                "-of", "json", str(path),
            ],
            text=True,
            stderr=subprocess.PIPE,
        )
        return json.loads(raw)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        fail(f"ffprobe could not inspect {path}: {exc}")


def main() -> None:
    if not VIDEO.is_file():
        fail(f"video file missing: {VIDEO}")
    if VIDEO.stat().st_size < 50_000:
        fail(f"video is suspiciously small: {VIDEO.stat().st_size} bytes")

    info = probe(VIDEO)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None:
        fail("no video stream")
    if audio is None:
        fail("no audio stream")

    width, height = video.get("width"), video.get("height")
    if (width, height) != (1080, 1920):
        fail(f"expected 1080x1920, got {width}x{height}")
    if video.get("codec_name") != "h264":
        fail(f"expected H.264 video, got {video.get('codec_name')}")
    if video.get("pix_fmt") != "yuv420p":
        fail(f"expected yuv420p pixel format, got {video.get('pix_fmt')}")
    if audio.get("codec_name") != "aac":
        fail(f"expected AAC audio, got {audio.get('codec_name')}")

    try:
        duration = float(info.get("format", {}).get("duration", 0))
    except (TypeError, ValueError):
        duration = 0.0
    if not 10 <= duration <= 180:
        fail(f"unexpected duration {duration:.2f}s")
    expected = float(os.getenv("EXPECTED_DURATION_SECONDS", "30"))
    tolerance = float(os.getenv("DURATION_TOLERANCE_SECONDS", "5"))
    if abs(duration - expected) > tolerance:
        fail(f"expected about {expected:.0f}s (±{tolerance:.0f}s), got {duration:.2f}s")

    # Probe metadata beside the selected video, so VIDEO_PATH overrides work.
    if not META.is_file():
        fail(f"metadata file missing: {META}")
    try:
        meta = json.loads(META.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"metadata JSON is unreadable: {exc}")
    if not isinstance(meta, dict):
        fail("metadata root must be a JSON object")
    for key in ("title", "description"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            fail(f"metadata '{key}' must be a non-empty string")
    tags = meta.get("tags")
    if not isinstance(tags, list) or not tags or not all(
        isinstance(tag, str) and tag.strip() for tag in tags
    ):
        fail("metadata 'tags' must be a non-empty list of non-empty strings")

    # Decode the whole file, not just its container header.
    decode = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(VIDEO), "-f", "null", "-"],
        text=True,
        capture_output=True,
    )
    if decode.returncode != 0:
        fail(f"video/audio decode check failed: {decode.stderr.strip()[:500]}")

    print(
        f"QC_PASS: {VIDEO} | {duration:.2f}s | "
        f"{width}x{height} | H.264 + AAC | full decode OK"
    )
    print("QC_PASS: metadata title/description/tags are valid")


if __name__ == "__main__":
    main()
