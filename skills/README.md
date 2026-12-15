# Knowledge Reels Master Skills

This repository integrates ten production skills. The GitHub Actions pipeline remains manual and review-first.

## Skill map
1. `reels-director/SKILL.md` — topic, audience, duration, scene plan.
2. `hindi-script-writer/SKILL.md` — factual Hindi scripts and hooks.
3. `visual-director/SKILL.md` — cinematic visual direction and licensed footage.
4. `hindi-voiceover/SKILL.md` — Hindi narration and voice checks.
5. `ffmpeg-editor/SKILL.md` — vertical assembly, audio mix and captions.
6. `cinematic-fx/SKILL.md` — motion, transitions and color treatment.
7. `github-automation/SKILL.md` — reproducible, manual GitHub Actions.
8. `video-qc/SKILL.md` — technical and editorial quality checks.
9. `youtube-seo/SKILL.md` — metadata and packaging.
10. `master-integrator/SKILL.md` — orchestration and approval gate.

## Non-negotiable publishing gate
- `create-short.yml` only renders and stores a review artifact.
- No schedule, auto-publish, auto-post, or auto-comment is enabled.
- `upload-approved.yml` is a separate manual workflow requiring the exact input `YES` and the reviewed workflow run ID.
- The user must watch the artifact and explicitly approve the upload. Never interpret a render request as upload approval.

## Free-first limits
Python, Pillow, FFmpeg and GitHub-hosted runners are used where available. GitHub Actions usage and artifact retention are subject to GitHub account limits. Edge TTS requires network access and may change availability. AI video-generation services and premium footage are not assumed to be free or available. Prefer original motion graphics and appropriately licensed footage; keep attribution in `output/credits.txt`.
