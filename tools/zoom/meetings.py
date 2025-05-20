from datetime import datetime
from typing import Any

from .client import ZoomClient
from agents import function_tool

@function_tool
def create_meeting(client: ZoomClient, user_id: str, topic: str, start_time: datetime,
                   duration: int, **kwargs: Any) -> dict:
    """Schedule a Zoom meeting for a user."""
    payload = {
        "topic": topic,
        "type": 2,  # scheduled meeting
        "start_time": start_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration": duration,
    }
    payload.update(kwargs)
    return client.post(f"/users/{user_id}/meetings", payload)

@function_tool
def get_meeting(client: ZoomClient, meeting_id: str) -> dict:
    return client.get(f"/meetings/{meeting_id}")

@function_tool
def update_meeting(client: ZoomClient, meeting_id: str, **kwargs: Any) -> dict:
    return client.patch(f"/meetings/{meeting_id}", kwargs)

@function_tool
def delete_meeting(client: ZoomClient, meeting_id: str) -> dict:
    return client.delete(f"/meetings/{meeting_id}")
