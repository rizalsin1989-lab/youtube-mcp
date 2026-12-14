"""Legacy entry point for Knowledge Reels' cinematic Amazing Facts generator.

The GitHub Actions workflow runs server.py directly. This file remains available
for manual runs and defaults to the Amazing Facts episode. It never uploads.
"""
import asyncio
import os

os.environ.setdefault("TOPIC", "facts")

from server import main


if __name__ == "__main__":
    asyncio.run(main())
