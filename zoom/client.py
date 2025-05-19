import json
from urllib import request, error


class ZoomClient:
    """Simple Zoom API client using standard library."""

    def __init__(self, api_key: str, base_url: str = "https://api.zoom.us/v2"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')

    def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        url = f"{self.base_url}{path}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        data = None
        if payload is not None:
            data = json.dumps(payload).encode()
        req = request.Request(url, method=method, headers=headers, data=data)
        try:
            with request.urlopen(req) as resp:
                resp_body = resp.read()
                return json.loads(resp_body.decode()) if resp_body else {}
        except error.HTTPError as exc:
            resp_body = exc.read().decode()
            raise RuntimeError(f"HTTP {exc.code}: {resp_body}") from None

    # Public helper methods

    def get(self, path: str) -> dict:
        return self._request("GET", path)

    def post(self, path: str, payload: dict) -> dict:
        return self._request("POST", path, payload)

    def patch(self, path: str, payload: dict) -> dict:
        return self._request("PATCH", path, payload)

    def delete(self, path: str) -> dict:
        return self._request("DELETE", path)
