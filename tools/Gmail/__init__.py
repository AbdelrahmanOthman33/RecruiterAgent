import base64
from email.mime.text import MIMEText
from typing import List, Optional, Sequence
from agents import function_tool


SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


def build_service(credentials_file: str):
    """Build and return a Gmail service using a service account."""
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    credentials = service_account.Credentials.from_service_account_file(
        credentials_file, scopes=SCOPES
    )
    delegated_credentials = credentials.with_subject(credentials.service_account_email)
    service = build("gmail", "v1", credentials=delegated_credentials)
    return service

@function_tool
def _create_message(
    sender: str,
    to: str,
    subject: str,
    body: str,
    cc: Optional[Sequence[str]] = None,
    bcc: Optional[Sequence[str]] = None,
) -> dict:
    message = MIMEText(body)
    message["to"] = to
    message["from"] = sender
    message["subject"] = subject
    if cc:
        message["cc"] = ", ".join(cc)
    if bcc:
        message["bcc"] = ", ".join(bcc)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}

@function_tool
def send_email(
    service,
    sender: str,
    to: str,
    subject: str,
    body: str,
    *,
    cc: Optional[Sequence[str]] = None,
    bcc: Optional[Sequence[str]] = None,
) -> dict:
    """Send an email via Gmail API."""
    message = _create_message(sender, to, subject, body, cc=cc, bcc=bcc)
    return (
        service.users()
        .messages()
        .send(userId=sender, body=message)
        .execute()
    )

@function_tool
def list_messages(
    service,
    user_id: str = "me",
    query: Optional[str] = None,
    label_ids: Optional[List[str]] = None,
    max_results: int = 100,
) -> dict:
    """List messages from a mailbox."""
    return (
        service.users()
        .messages()
        .list(userId=user_id, q=query, labelIds=label_ids, maxResults=max_results)
        .execute()
    )

@function_tool
def get_message(service, user_id: str, msg_id: str) -> dict:
    """Retrieve a single message."""
    return (
        service.users()
        .messages()
        .get(userId=user_id, id=msg_id, format="full")
        .execute()
    )

@function_tool
def create_draft(
    service,
    sender: str,
    to: str,
    subject: str,
    body: str,
    *,
    cc: Optional[Sequence[str]] = None,
    bcc: Optional[Sequence[str]] = None,
) -> dict:
    """Create a draft message."""
    message = _create_message(sender, to, subject, body, cc=cc, bcc=bcc)
    return (
        service.users()
        .drafts()
        .create(userId=sender, body={"message": message})
        .execute()
    )

@function_tool
def list_threads(
    service,
    user_id: str = "me",
    query: Optional[str] = None,
    label_ids: Optional[List[str]] = None,
    max_results: int = 100,
) -> dict:
    """List threads from a mailbox."""
    return (
        service.users()
        .threads()
        .list(userId=user_id, q=query, labelIds=label_ids, maxResults=max_results)
        .execute()
    )

@function_tool
def get_thread(service, user_id: str, thread_id: str) -> dict:
    """Retrieve a single thread."""
    return (
        service.users()
        .threads()
        .get(userId=user_id, id=thread_id, format="full")
        .execute()
    )

@function_tool
def reply_to_thread(
    service,
    sender: str,
    to: str,
    subject: str,
    body: str,
    thread_id: str,
    *,
    cc: Optional[Sequence[str]] = None,
    bcc: Optional[Sequence[str]] = None,
) -> dict:
    """Reply to an existing thread."""
    message = _create_message(sender, to, subject, body, cc=cc, bcc=bcc)
    return (
        service.users()
        .messages()
        .send(userId=sender, body=message, threadId=thread_id)
        .execute()
    )

