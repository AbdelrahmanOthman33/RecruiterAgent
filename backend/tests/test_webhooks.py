from fastapi.testclient import TestClient
from webhooks.main import app


def test_greenhouse_webhook():
    client = TestClient(app)
    payload = {"candidate_id": 1}
    resp = client.post("/webhooks/greenhouse/application", json=payload)
    assert resp.status_code == 200
    assert resp.json() == {"status": "received"}
