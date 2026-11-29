import base64

from email_assistant.preprocessing import (
    clean_text,
    html_to_text
)

from pathlib import Path
from email import policy
from email.parser import BytesParser

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]

ROOT_DIR = Path(__file__).resolve().parent.parent

CREDENTIALS_PATH = ROOT_DIR / "credentials.json"
TOKEN_PATH = ROOT_DIR / "token.json"


# 1. OAuth authentication
def get_gmail_service():

    creds = None

    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_PATH),
            SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:

            creds.refresh(Request())

        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH),
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        TOKEN_PATH.write_text(
            creds.to_json(),
            encoding="utf-8"
        )

    return build(
        "gmail",
        "v1",
        credentials=creds
    )


# 2. Read inbox messages
def list_emails(service, max_results=5):

    response = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=max_results
    ).execute()

    return response.get("messages", [])


# 3. Get a single email
def get_email(service, message_id):

    response = service.users().messages().get(
        userId="me",
        id=message_id,
        format="raw"
    ).execute()

    raw = response["raw"]

    decoded = base64.urlsafe_b64decode(
        raw + "=" * (-len(raw) % 4)
    )

    message = BytesParser(
        policy=policy.default
    ).parsebytes(decoded)

    # 1. Extract plain text
    plain_part = message.get_body(
        preferencelist=("plain",)
    )

    # 2. Extract HTML
    html_part = message.get_body(
        preferencelist=("html",)
    )

    body = ""

    # 3. Prefer plain text
    if plain_part is not None:

        body = clean_text(
            plain_part.get_content()
        )

    # 4. Fall back to HTML
    if (
        not body
        or "might not support html" in body.lower()
    ) and html_part is not None:

        body = html_to_text(
            html_part.get_content()
        )

    # 5. Fall back to snippet
    if not body:

        body = clean_text(
            response.get("snippet", "")
        )

    return {
        "author": str(message.get("From", "")),
        "to": str(message.get("To", "")),
        "subject": clean_text(
            str(message.get("Subject", ""))
        ),
        "email_thread": body
    }


def get_mailbox_profile(service):

    return service.users().getProfile(
        userId="me"
    ).execute()


def get_recent_messages(service, since):

    message_ids = []
    page_token = None

    while True:

        response = service.users().messages().list(
            userId="me",
            labelIds=["INBOX"],
            q=f"after:{since}",
            maxResults=500,
            pageToken=page_token
        ).execute()

        for message in response.get("messages", []):
            message_ids.append(message["id"])

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    return list(dict.fromkeys(message_ids))


def get_new_messages(service, history_id):

    message_ids = []
    page_token = None

    while True:

        response = service.users().history().list(
            userId="me",
            startHistoryId=history_id,
            historyTypes=["messageAdded"],
            labelId="INBOX",
            pageToken=page_token
        ).execute()

        for history in response.get("history", []):

            for item in history.get("messagesAdded", []):

                message_ids.append(
                    item["message"]["id"]
                )

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    return (
        list(dict.fromkeys(message_ids)),
        response["historyId"]
    )