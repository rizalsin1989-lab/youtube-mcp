# Knowledge Reels — Cinematic Video Automation

This repository creates Hindi educational Shorts/Reels and saves each render as a review artifact. It is free-first and review-first.

## Branch
The integrated upgrade is being developed on `knowledge-reels-master`. The existing `main` and `cinematic-upgrade` branches are preserved.

## Android-friendly workflow

1. Open **Actions** in GitHub.
2. Select **1. Make Cinematic Short for Review**.
3. Tap **Run workflow**, choose a topic and Hindi voice, then start it.
4. When the run completes, open its **Artifacts** section and download `review-video`.
5. Watch `short.mp4` and check the metadata/credits.
6. Stop here unless you explicitly approve publishing.

The render workflow never uploads or posts anything.

## Upload approval gate

Only after watching and explicitly approving the exact MP4:

1. Open **2. Upload Approved Short** → **Run workflow**.
2. Enter the GitHub workflow **run ID** for the reviewed render (the number in the URL `/actions/runs/RUN_ID`, not the run number shown in the list).
3. Type exactly `YES`.
4. Choose visibility. Private is the default.

This is a separate manual workflow. It downloads the artifact from the selected run, checks that the MP4 and metadata exist, checks OAuth, and only then uploads. Do not run it without the user's explicit approval. No scheduled publishing, auto-posting, auto-commenting or Instagram upload is configured.

## Integrated production skills

See [skills/README.md](skills/README.md) for all ten modules and their responsibilities. The production pipeline covers direction, Hindi scripts, visual planning, voiceover, FFmpeg editing, cinematic finishing, GitHub automation, QC, SEO and orchestration.

## Free-first tools and limitations

- Python, Pillow and FFmpeg: free/open-source.
- GitHub Actions: subject to the account's included usage and artifact limits.
- Edge TTS: network-based service; availability and voices can change.
- AI video generators and premium stock are not assumed free. When unavailable, use original motion graphics and appropriately licensed footage.
- Always retain attribution in `output/credits.txt` for third-party footage.

## OAuth secrets

For YouTube upload only, configure these GitHub Actions secrets in repository settings:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`

Never paste secrets or refresh tokens into chat, source files, logs or screenshots. Rendering previews does not require YouTube OAuth secrets.

## QC

The render workflow runs `python qc_video.py` before uploading the preview artifact. It checks the MP4, audio/video streams, H.264/AAC codecs, 1080x1920 portrait dimensions, duration and metadata. QC is technical validation, not a substitute for watching the preview.
