import os
try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - yaml may not be installed
    yaml = None
from urllib import request, parse


class SlackClient:
    """Simple Slack API client for recruiter automation."""

    def __init__(self, token: str | None = None, config_path: str = "config/config.yaml"):
        self.token = token or os.getenv("SLACK_API_TOKEN")
        if not self.token and os.path.exists(config_path) and yaml is not None:
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                self.token = data.get("slack_token")
        if not self.token:
            raise ValueError("Slack API token is required")
        self.base_url = "https://slack.com/api"
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def _post(self, endpoint: str, payload: dict) -> bytes:
        url = f"{self.base_url}/{endpoint}"
        data = parse.urlencode(payload).encode()
        req = request.Request(url, data=data, headers=self.headers)
        with request.urlopen(req) as resp:
            return resp.read()

    def _get(self, endpoint: str, params: dict | None = None) -> bytes:
        query = parse.urlencode(params or {})
        url = f"{self.base_url}/{endpoint}?{query}"
        req = request.Request(url, headers=self.headers)
        with request.urlopen(req) as resp:
            return resp.read()

    def send_message(self, channel: str, text: str) -> bytes:
        payload = {"channel": channel, "text": text}
        return self._post("chat.postMessage", payload)

    def create_channel(self, name: str, is_private: bool = False) -> bytes:
        payload = {"name": name, "is_private": is_private}
        return self._post("conversations.create", payload)

    def invite_user(self, channel: str, user: str) -> bytes:
        payload = {"channel": channel, "users": user}
        return self._post("conversations.invite", payload)

    def schedule_message(self, channel: str, text: str, post_at: int) -> bytes:
        payload = {"channel": channel, "text": text, "post_at": post_at}
        return self._post("chat.scheduleMessage", payload)

    def list_channels(self) -> bytes:
        return self._get("conversations.list")

    def get_user_info(self, user: str) -> bytes:
        params = {"user": user}
        return self._get("users.info", params)
