from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.middleware.cache_headers import CacheHeadersMiddleware

app = FastAPI()
app.add_middleware(CacheHeadersMiddleware)

@app.get("/data")
def get_data():
    return {"hello": "world"}

client = TestClient(app)


def test_returns_304_when_etag_matches():
    first = client.get("/data")
    assert first.status_code == 200
    etag = first.headers.get("ETag")
    assert etag

    second = client.get("/data", headers={"If-None-Match": etag})
    assert second.status_code == 304
    assert not second.content
