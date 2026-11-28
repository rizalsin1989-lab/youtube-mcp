
import os
import re
from urllib.parse import urlparse, parse_qs

from mcp.server.fastmcp import FastMCP
from youtube_transcript_api import YouTubeTranscriptApi

mcp = FastMCP(
    "YouTube MCP Server",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8000))
)


def extract_video_id(video_url: str) -> str:
    if re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_url):
        return video_url

    parsed = urlparse(video_url)

    if parsed.hostname in ("youtu.be", "www.youtu.be"):
        return parsed.path.strip("/").split("/")[0]

    if parsed.hostname and "youtube.com" in parsed.hostname:
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [""])[0]

        parts = parsed.path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] in ("shorts", "embed"):
            return parts[1]

    raise ValueError("Invalid YouTube video URL")


@mcp.tool()
def get_youtube_transcript(video_url: str) -> str:
    """Get the transcript of a YouTube video using its URL or video ID."""

    video_id = extract_video_id(video_url)

    transcript = YouTubeTranscriptApi().fetch(video_id)

    return "\n".join(
        item.text for item in transcript
    )


@mcp.tool()
def summarize_video_info(video_url: str) -> str:
    """Get video transcript text for AI summarization."""

    return get_youtube_transcript(video_url)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
