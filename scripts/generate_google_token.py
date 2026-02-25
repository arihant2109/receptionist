"""
Generate Google OAuth token for Gmail + Calendar (run once for local setup).
Requires credentials.json from Google Cloud Console (OAuth 2.0 Desktop app).
Saves token.json - set GOOGLE_CREDENTIALS_PATH to this file in .env
"""
import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/calendar.events",
]

CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"


def main():
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    creds_path = project_root / CREDENTIALS_FILE
    token_path = project_root / TOKEN_FILE

    if not creds_path.exists():
        print(f"Create credentials.json from Google Cloud Console:")
        print("  1. Create project at https://console.cloud.google.com")
        print("  2. Enable Gmail API + Google Calendar API")
        print("  3. Create OAuth 2.0 Desktop credentials")
        print(f"  4. Save as {creds_path}")
        return

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as f:
            f.write(creds.to_json())
        print(f"Token saved to {token_path}")
    else:
        print(f"Token already valid at {token_path}")

    print(f"\nAdd to .env: GOOGLE_CREDENTIALS_PATH={token_path}")


if __name__ == "__main__":
    main()
