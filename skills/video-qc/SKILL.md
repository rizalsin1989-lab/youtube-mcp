# Video QC Skill

Run technical checks before a preview is marked ready.

- Verify the file exists and is non-empty.
- Verify H.264 video, AAC audio, 1080x1920 portrait dimensions and a valid duration.
- Verify at least one audio stream and a non-zero video stream.
- Confirm metadata JSON parses and contains title, description and tags.
- Reject malformed, unexpectedly short or wrong-orientation videos.
- Provide clear QC results; do not claim visual quality has been checked unless frames were actually inspected.
