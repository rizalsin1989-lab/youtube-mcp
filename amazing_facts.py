"""Backward-compatible entry point for the cinematic review-video generator.

The active GitHub Actions workflow runs server.py directly. This legacy filename
now delegates to that same safe pipeline and never uploads to YouTube.
"""
import asyncio

from server import main


if __name__ == "__main__":
    asyncio.run(main())
