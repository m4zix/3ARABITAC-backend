import base64
import pickle
from email.mime.text import MIMEText
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from app.core.config import settings

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def get_gmail_service():
    # Load OAuth2 credentials from token.pickle
    with open("token.pickle", "rb") as token_file:
        creds = pickle.load(token_file)

    service = build("gmail", "v1", credentials=creds)
    return service


def send_email(to_email: str, subject: str, message: str):
    service = get_gmail_service()

    # Create MIME message
    mime_message = MIMEText(message, "html", "utf-8")
    mime_message["to"] = to_email
    mime_message["from"] = settings.sender_email
    mime_message["subject"] = subject

    # Encode message for Gmail API
    raw = base64.urlsafe_b64encode(mime_message.as_bytes()).decode()

    try:
        service.users().messages().send(userId="me", body={"raw": raw}).execute()
        print(f"Email sent to {to_email}")
    except Exception as e:
        print("Failed to send email:", e)
