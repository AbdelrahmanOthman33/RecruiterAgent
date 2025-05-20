"""Slack tool functions for recruiter automation."""

from typing import Optional

from agents import function_tool

from .client import SlackClient

_client: Optional[SlackClient] = None


def _get_client() -> SlackClient:
    """Get or create a :class:`SlackClient` using environment configuration."""
    global _client
    if _client is None:
        _client = SlackClient()
    return _client


@function_tool
def send_message(channel: str, text: str) -> bytes:
    """Send a message to a Slack ``channel``."""
    return _get_client().send_message(channel, text)


@function_tool
def create_channel(name: str, is_private: bool = False) -> bytes:
    """Create a new Slack channel."""
    return _get_client().create_channel(name, is_private)


@function_tool
def invite_user(channel: str, user: str) -> bytes:
    """Invite ``user`` to a Slack ``channel``."""
    return _get_client().invite_user(channel, user)


@function_tool
def schedule_message(channel: str, text: str, post_at: int) -> bytes:
    """Schedule ``text`` to be posted in ``channel`` at ``post_at`` timestamp."""
    return _get_client().schedule_message(channel, text, post_at)


@function_tool
def list_channels() -> bytes:
    """List available Slack channels."""
    return _get_client().list_channels()


@function_tool
def get_user_info(user: str) -> bytes:
    """Retrieve Slack user information."""
    return _get_client().get_user_info(user)


__all__ = [
    "SlackClient",
    "send_message",
    "create_channel",
    "invite_user",
    "schedule_message",
    "list_channels",
    "get_user_info",
]
