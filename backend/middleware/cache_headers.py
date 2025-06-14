from __future__ import annotations

import hashlib
import json
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, StreamingResponse


class CacheHeadersMiddleware(BaseHTTPMiddleware):
    """Add ETag headers and handle conditional requests."""

    async def dispatch(self, request: Request, call_next: Callable):
        response = await call_next(request)

        status = response.status_code
        content_type = response.headers.get("content-type", "")

        # Skip caching for streaming responses
        if isinstance(response, StreamingResponse):
            return response

        if 200 <= status < 300 and status != 204 and content_type.startswith(
            "application/json"
        ):
            # Read the response body
            body_bytes = await response.body()
            try:
                data = json.loads(body_bytes)
            except Exception:
                return response

            canonical = json.dumps(data, separators=(",", ":"), sort_keys=True)
            etag = hashlib.md5(canonical.encode("utf-8")).hexdigest()

            if request.headers.get("if-none-match") == etag:
                return Response(status_code=304)

            # Rebuild the response with the cached body
            new_response = Response(
                content=canonical,
                status_code=status,
                media_type="application/json",
                headers=dict(response.headers),
            )
            new_response.headers["ETag"] = etag
            return new_response

        return response
