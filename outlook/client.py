import os
import json
import urllib.request


class OutlookClient:
    """Client for Outlook (Microsoft Graph) API using urllib."""

    def __init__(self, access_token: str | None = None):
        self.base_url = "https://graph.microsoft.com/v1.0"
        self.access_token = access_token or os.getenv("OUTLOOK_TOKEN")
        if not self.access_token:
            raise ValueError("Outlook access token is required")

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    def _request(self, method: str, endpoint: str, data: dict | None = None):
        url = f"{self.base_url}{endpoint}"
        req = urllib.request.Request(url, method=method)
        for k, v in self._headers().items():
            req.add_header(k, v)
        if data is not None:
            req.data = json.dumps(data).encode()
        with urllib.request.urlopen(req) as resp:
            text = resp.read()
            return json.loads(text.decode()) if text else {}

    def get(self, endpoint: str):
        return self._request("GET", endpoint)

    def post(self, endpoint: str, json=None):
        return self._request("POST", endpoint, json)
