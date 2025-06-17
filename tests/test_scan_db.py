from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_scan_db_not_found():
    resp = client.get("/jobs/invalid/scan-db")
    assert resp.status_code == 404
