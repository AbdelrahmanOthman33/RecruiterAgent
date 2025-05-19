import pytest
import requests
from unittest.mock import patch, Mock
from app.services.greenhouse import GreenhouseService
from app.core.exceptions import GreenhouseAPIError

@pytest.fixture
def greenhouse_service():
    """Create a Greenhouse service instance for testing."""
    return GreenhouseService()

def test_get_activity_feed_success(greenhouse_service):
    """Test successful activity feed retrieval."""
    mock_response = Mock()
    mock_response.json.return_value = {
        "notes": [],
        "emails": [],
        "activities": []
    }
    mock_response.raise_for_status.return_value = None
    
    with patch('requests.request', return_value=mock_response) as mock_request:
        result = greenhouse_service.get_activity_feed(123)
        
        assert result == {"notes": [], "emails": [], "activities": []}
        mock_request.assert_called_once()
        assert mock_request.call_args[1]['url'] == f"{greenhouse_service.base_url}/candidates/123/activity_feed"

def test_get_activity_feed_rate_limit(greenhouse_service):
    """Test rate limit handling."""
    mock_response = Mock()
    mock_response.status_code = 429
    mock_response.headers = {'Retry-After': '60'}
    
    with patch('requests.request', return_value=mock_response) as mock_request:
        with pytest.raises(GreenhouseAPIError) as exc_info:
            greenhouse_service.get_activity_feed(123)
        
        assert "Rate limit exceeded" in str(exc_info.value)
        assert exc_info.value.status_code == 429

def test_get_activity_feed_connection_error(greenhouse_service):
    """Test connection error handling."""
    with patch('requests.request', side_effect=requests.exceptions.ConnectionError):
        with pytest.raises(GreenhouseAPIError) as exc_info:
            greenhouse_service.get_activity_feed(123)
        
        assert "Failed to connect to Greenhouse API" in str(exc_info.value)

def test_get_activity_feed_timeout(greenhouse_service):
    """Test timeout handling."""
    with patch('requests.request', side_effect=requests.exceptions.Timeout):
        with pytest.raises(GreenhouseAPIError) as exc_info:
            greenhouse_service.get_activity_feed(123)
        
        assert "Request to Greenhouse API timed out" in str(exc_info.value)

def test_get_activity_feed_http_error(greenhouse_service):
    """Test HTTP error handling."""
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError()
    
    with patch('requests.request', return_value=mock_response) as mock_request:
        with pytest.raises(GreenhouseAPIError) as exc_info:
            greenhouse_service.get_activity_feed(123)
        
        assert "HTTP error occurred" in str(exc_info.value)
        assert exc_info.value.status_code == 404 