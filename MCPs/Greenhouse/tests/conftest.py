import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from app.main import app
from app.services.greenhouse import GreenhouseService

@pytest.fixture
def client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)

@pytest.fixture
def mock_greenhouse_service():
    """Create a mock Greenhouse service."""
    with patch('app.api.v1.endpoints.activity_feed.GreenhouseService') as mock:
        service = Mock(spec=GreenhouseService)
        mock.return_value = service
        yield service

@pytest.fixture
def sample_activity_feed():
    """Sample activity feed data for testing."""
    return {
        "notes": [
            {
                "id": 12345,
                "created_at": "2024-01-01T12:00:00Z",
                "body": "Test note",
                "user": {
                    "id": 1,
                    "first_name": "John",
                    "last_name": "Doe",
                    "name": "John Doe",
                    "employee_id": "12345"
                },
                "private": False,
                "visibility": "public"
            }
        ],
        "emails": [
            {
                "id": 67890,
                "created_at": "2024-01-01T13:00:00Z",
                "subject": "Test Email",
                "body": "Test email body",
                "to": "test@example.com",
                "from": "sender@example.com",
                "cc": None,
                "user": {
                    "id": 1,
                    "first_name": "John",
                    "last_name": "Doe",
                    "name": "John Doe",
                    "employee_id": "12345"
                }
            }
        ],
        "activities": [
            {
                "id": 54321,
                "created_at": "2024-01-01T14:00:00Z",
                "subject": "Test Activity",
                "body": "Test activity body",
                "user": {
                    "id": 1,
                    "first_name": "John",
                    "last_name": "Doe",
                    "name": "John Doe",
                    "employee_id": "12345"
                }
            }
        ]
    } 