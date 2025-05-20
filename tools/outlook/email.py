from typing import Iterable, Optional

from .client import OutlookClient
from agents import function_tool

@function_tool
def send_mail(subject: str, body: str, to: Iterable[str], cc: Optional[Iterable[str]] = None,
              client: Optional[OutlookClient] = None):
    """Send an email using Outlook."""
    client = client or OutlookClient()
    message = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": body
            },
            "toRecipients": [{"emailAddress": {"address": addr}} for addr in to]
        }
    }
    if cc:
        message["message"]["ccRecipients"] = [
            {"emailAddress": {"address": addr}} for addr in cc
        ]
    return client.post("/me/sendMail", json=message)

@function_tool
def list_inbox(top: int = 10, client: Optional[OutlookClient] = None):
    """List messages in the inbox."""
    client = client or OutlookClient()
    endpoint = f"/me/mailFolders/inbox/messages?$top={top}"
    return client.get(endpoint)

@function_tool
def list_threads(top: int = 10, client: Optional[OutlookClient] = None):
    """List conversation threads."""
    client = client or OutlookClient()
    endpoint = f"/me/conversations?$top={top}"
    return client.get(endpoint)

@function_tool
def list_thread_messages(conversation_id: str, client: Optional[OutlookClient] = None):
    """List messages in a conversation thread."""
    client = client or OutlookClient()
    endpoint = f"/me/messages?$filter=conversationId eq '{conversation_id}'"
    return client.get(endpoint)

@function_tool
def reply_to_message(message_id: str, body: str, to: Optional[Iterable[str]] = None,
                     cc: Optional[Iterable[str]] = None,
                     bcc: Optional[Iterable[str]] = None,
                     client: Optional[OutlookClient] = None):
    """Reply to a message."""
    client = client or OutlookClient()
    payload: dict = {"comment": body}
    recipients: dict = {}
    if to:
        recipients["toRecipients"] = [{"emailAddress": {"address": a}} for a in to]
    if cc:
        recipients["ccRecipients"] = [{"emailAddress": {"address": a}} for a in cc]
    if bcc:
        recipients["bccRecipients"] = [{"emailAddress": {"address": a}} for a in bcc]
    if recipients:
        payload["message"] = recipients
    return client.post(f"/me/messages/{message_id}/reply", json=payload)

@function_tool
def get_message_recipients(message_id: str, client: Optional[OutlookClient] = None):
    """Return the To/CC/BCC recipients of a message."""
    client = client or OutlookClient()
    endpoint = f"/me/messages/{message_id}?$select=toRecipients,ccRecipients,bccRecipients"
    return client.get(endpoint)
