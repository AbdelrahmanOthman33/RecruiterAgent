"""Google Calendar utilities for recruiters."""

from datetime import datetime
from typing import Iterable, Optional
from agents import function_tool

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def build_service(credentials_file: str):
    """Build and return a Google Calendar service using a service account."""
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    credentials = service_account.Credentials.from_service_account_file(
        credentials_file, scopes=SCOPES
    )
    delegated_credentials = credentials.with_subject(credentials.service_account_email)
    service = build("calendar", "v3", credentials=delegated_credentials)
    return service

@function_tool
def create_event(
    service,
    calendar_id: str,
    summary: str,
    start: datetime,
    end: datetime,
    *,
    attendees: Optional[Iterable[str]] = None,
    timezone: str = "UTC",
) -> dict:
    """Create a calendar event."""
    body = {
        "summary": summary,
        "start": {"dateTime": start.isoformat(), "timeZone": timezone},
        "end": {"dateTime": end.isoformat(), "timeZone": timezone},
    }
    if attendees:
        body["attendees"] = [{"email": a} for a in attendees]
    return (
        service.events()
        .insert(calendarId=calendar_id, body=body)
        .execute()
    )

@function_tool
def list_events(
    service,
    calendar_id: str,
    time_min: datetime,
    time_max: datetime,
    *,
    max_results: int = 100,
) -> dict:
    """List events within a time range."""
    return (
        service.events()
        .list(
            calendarId=calendar_id,
            timeMin=time_min.isoformat(),
            timeMax=time_max.isoformat(),
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

@function_tool
def update_event(
    service,
    calendar_id: str,
    event_id: str,
    *,
    summary: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    attendees: Optional[Iterable[str]] = None,
    timezone: str = "UTC",
) -> dict:
    """Edit an existing event."""

    body = {}
    if summary is not None:
        body["summary"] = summary
    if start is not None:
        body["start"] = {"dateTime": start.isoformat(), "timeZone": timezone}
    if end is not None:
        body["end"] = {"dateTime": end.isoformat(), "timeZone": timezone}
    if attendees is not None:
        body["attendees"] = [{"email": a} for a in attendees]

    return (
        service.events()
        .patch(calendarId=calendar_id, eventId=event_id, body=body)
        .execute()
    )

@function_tool
def cancel_event(service, calendar_id: str, event_id: str) -> None:
    """Cancel (delete) a calendar event."""

    (
        service.events()
        .delete(calendarId=calendar_id, eventId=event_id)
        .execute()
    )

@function_tool
def reschedule_event(
    service,
    calendar_id: str,
    event_id: str,
    start: datetime,
    end: datetime,
    *,
    timezone: str = "UTC",
) -> dict:
    """Convenience helper to move an event to a new time."""

    return update_event(
        service,
        calendar_id,
        event_id,
        start=start,
        end=end,
        timezone=timezone,
    )
