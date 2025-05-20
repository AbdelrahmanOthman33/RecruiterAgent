from datetime import datetime
from typing import Iterable, Optional

from .client import OutlookClient
from agents import function_tool

ISO_FORMAT = "%Y-%m-%dT%H:%M:%S"

@function_tool
def create_event(subject: str, content: str, start: datetime, end: datetime,
                 attendees: Iterable[str], client: Optional[OutlookClient] = None):
    """Create a calendar event."""
    client = client or OutlookClient()
    body = {
        "subject": subject,
        "body": {
            "contentType": "HTML",
            "content": content
        },
        "start": {"dateTime": start.strftime(ISO_FORMAT), "timeZone": "UTC"},
        "end": {"dateTime": end.strftime(ISO_FORMAT), "timeZone": "UTC"},
        "attendees": [
            {
                "emailAddress": {"address": addr},
                "type": "required"
            } for addr in attendees
        ]
    }
    return client.post("/me/events", json=body)

@function_tool
def list_events(start: datetime, end: datetime, client: Optional[OutlookClient] = None):
    """List calendar events within a range."""
    client = client or OutlookClient()
    params = (
        f"/me/calendarView?startDateTime={start.strftime(ISO_FORMAT)}"
        f"&endDateTime={end.strftime(ISO_FORMAT)}"
    )
    return client.get(params)
