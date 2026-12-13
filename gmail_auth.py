from pathlib import Path

from dotenv import set_key
from google_auth_oauthlib.flow import InstalledAppFlow

from core.config import (
    GMAIL_CLIENT_CONFIG,
    GMAIL_SCOPES
)


def authorize_gmail():

    flow = InstalledAppFlow.from_client_config(
        GMAIL_CLIENT_CONFIG,
        scopes=GMAIL_SCOPES,
        autogenerate_code_verifier=True
    )

    credentials = flow.run_local_server(
        port=0,
        access_type="offline",
        prompt="consent"
    )

    if not credentials.refresh_token:
        raise RuntimeError("Refresh token not received.")

    env_path = Path(__file__).resolve().parent / ".env"

    set_key(
        str(env_path),
        "GMAIL_REFRESH_TOKEN",
        credentials.refresh_token
    )

    print("Gmail authorization successful!")
    print("Refresh token securely saved to .env")


if __name__ == "__main__":
    authorize_gmail()