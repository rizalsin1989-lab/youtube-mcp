# Hindi Mythology YouTube Shorts Automation

This repository makes Hindi mythology and history Shorts and uploads it to YouTube only after you approve it.

## One-time Google OAuth setup

1. In Google Cloud Console, select the project used for this YouTube channel.
2. Make sure **YouTube Data API v3** is enabled.
3. In Google Auth Platform, configure the OAuth consent screen. If the app is in **Testing**, add the Google account that owns the YouTube channel as a test user. Testing-mode refresh tokens for external apps normally expire after 7 days.
4. Open **Clients** and use the existing **Web application** OAuth client. Do not create a new client unless the old client is unavailable.
5. Under **Authorized redirect URIs**, add exactly:
   `https://developers.google.com/oauthplayground`
6. Open [Google OAuth 2.0 Playground](https://developers.google.com/oauthplayground). Tap the gear icon:
   - Enable **Use your own OAuth credentials**.
   - Enter the Client ID and Client Secret from the same Web application client.
   - Close settings.
7. In Step 1, enter this scope:
   `https://www.googleapis.com/auth/youtube.upload`
   Then authorize the APIs using the Google account that owns the YouTube channel.
8. In Step 2, tap **Exchange authorization code for tokens**. Copy the **Refresh token** only. Never share it in chat or screenshots.
9. In GitHub, open this repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**. Add these exact names:
   - `YOUTUBE_CLIENT_ID` = OAuth Client ID
   - `YOUTUBE_CLIENT_SECRET` = OAuth Client Secret
   - `YOUTUBE_REFRESH_TOKEN` = Refresh token from OAuth Playground

All three values must belong to the same OAuth client. Do not paste any of these values into source code, issues, or chat.

## Make, review, upload

1. Actions -> **1. Make Short for Review** -> Run workflow. Nothing is uploaded.
2. Open the finished run, download **review-video** and watch it.
3. Only if you approve: Actions -> **2. Upload Approved Short** -> Run workflow. Enter the run number from step 2, type `YES`, choose visibility (default: private).

Scripts, titles and descriptions are in `topics.py`. There is no scheduled run.

## Login errors

If the token reports `invalid_grant`, generate a fresh refresh token using the same Client ID and Client Secret, then replace the GitHub secret. If the consent screen is still in Testing, the refresh token may expire after 7 days.
