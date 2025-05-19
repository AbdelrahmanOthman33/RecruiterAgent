import pytest
from fastapi import status
from app.core.exceptions import GreenhouseAPIError

def test_get_activity_feed_success(client, mock_greenhouse_service, sample_activity_feed):
    """Test successful retrieval of activity feed."""
    mock_greenhouse_service.get_activity_feed.return_value = sample_activity_feed
    
    response = client.get("/api/v1/candidates/123/activity_feed")
    
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == sample_activity_feed
    mock_greenhouse_service.get_activity_feed.assert_called_once_with(123)

def test_get_activity_feed_not_found(client, mock_greenhouse_service):
    """Test handling of non-existent candidate."""
    mock_greenhouse_service.get_activity_feed.side_effect = GreenhouseAPIError(
        "Candidate not found",
        status_code=404
    )
    
    response = client.get("/api/v1/candidates/999/activity_feed")
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Candidate not found"

def test_get_activity_feed_rate_limit(client, mock_greenhouse_service):
    """Test handling of rate limiting."""
    mock_greenhouse_service.get_activity_feed.side_effect = GreenhouseAPIError(
        "Rate limit exceeded",
        status_code=429
    )
    
    response = client.get("/api/v1/candidates/123/activity_feed")
    
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert response.json()["detail"] == "Rate limit exceeded"

def test_get_activity_feed_server_error(client, mock_greenhouse_service):
    """Test handling of server errors."""
    mock_greenhouse_service.get_activity_feed.side_effect = GreenhouseAPIError(
        "Internal server error",
        status_code=500
    )
    
    response = client.get("/api/v1/candidates/123/activity_feed")
    
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json()["detail"] == "Internal server error" 