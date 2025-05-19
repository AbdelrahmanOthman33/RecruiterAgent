import os
import json
from typing import Any, Dict, Optional
from urllib import request, parse

GITHUB_API_URL = "https://api.github.com"

class GitHubClient:
    def __init__(self, token: Optional[str] = None):
        self.token = token or os.getenv("GITHUB_TOKEN")

    def request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{GITHUB_API_URL}{endpoint}"
        if params:
            query = parse.urlencode(params)
            url = f"{url}?{query}"
        req = request.Request(url, method=method.upper())
        if self.token:
            req.add_header("Authorization", f"token {self.token}")
        req.add_header("Accept", "application/vnd.github+json")
        with request.urlopen(req) as resp:
            if resp.status >= 400:
                raise Exception(f"GitHub API error: {resp.status}")
            return json.loads(resp.read().decode())
