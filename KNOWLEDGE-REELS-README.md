# KNOWLEDGE REELS — Free Cloud Video Factory

This isolated branch creates a vertical Hindi GK quiz Short using GitHub Actions, Pillow, FFmpeg and the free edge-tts package.

## First test
1. Open the **Actions** tab.
2. Select **Knowledge Reels - Free Cloud Video Factory**.
3. Tap **Run workflow**.
4. Wait for the run to finish.
5. Open the run, scroll to **Artifacts**, and download **Knowledge-Reels-GK-Quiz**.
6. Review the MP4 on your phone.

## Safety
- This workflow only creates a video artifact.
- It does **not** upload anything to YouTube.
- No YouTube credentials, OAuth tokens, paid AI credits, or Render service are required.
- Upload automation can be added later as a separate, approval-gated step.

## Notes
- The first sample contains five evergreen GK questions. Verify facts before publishing.
- Hindi voice uses edge-tts voice hi-IN-SwaraNeural; network access is needed during generation.
- GitHub-hosted runner availability and free-minute limits depend on the account and repository visibility.
