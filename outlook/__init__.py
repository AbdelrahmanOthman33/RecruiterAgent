"""Outlook automation utilities for recruiters."""

from .client import OutlookClient
from .email import (
    send_mail,
    list_inbox,
    list_threads,
    list_thread_messages,
    reply_to_message,
    get_message_recipients,
)
from .calendar import create_event, list_events

__all__ = [
    "OutlookClient",
    "send_mail",
    "list_inbox",
    "list_threads",
    "list_thread_messages",
    "reply_to_message",
    "get_message_recipients",
    "create_event",
    "list_events",
]
