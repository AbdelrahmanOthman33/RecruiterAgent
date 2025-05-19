from typing import Dict, Any, Optional
import requests
from requests.exceptions import RequestException
from app.core.config import settings
from app.core.exceptions import GreenhouseAPIError

class GreenhouseService:
    def __init__(self):
        self.base_url = settings.GREENHOUSE_BASE_URL
        self.auth = (settings.GREENHOUSE_API_TOKEN, '')
        self.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make a request to the Greenhouse API with proper error handling.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            params: Query parameters
            json: JSON body for POST/PUT requests
            **kwargs: Additional arguments for requests
            
        Returns:
            Dict containing the API response
            
        Raises:
            GreenhouseAPIError: If the API request fails
        """
        url = f"{self.base_url}/{endpoint}"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                auth=self.auth,
                headers=self.headers,
                params=params,
                json=json,
                **kwargs
            )
            
            # Handle rate limiting
            if response.status_code == 429:
                retry_after = int(response.headers.get('Retry-After', 60))
                raise GreenhouseAPIError(
                    f"Rate limit exceeded. Try again in {retry_after} seconds.",
                    status_code=429
                )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.HTTPError as e:
            raise GreenhouseAPIError(
                f"HTTP error occurred: {str(e)}",
                status_code=e.response.status_code
            )
        except requests.exceptions.ConnectionError:
            raise GreenhouseAPIError("Failed to connect to Greenhouse API")
        except requests.exceptions.Timeout:
            raise GreenhouseAPIError("Request to Greenhouse API timed out")
        except requests.exceptions.RequestException as e:
            raise GreenhouseAPIError(f"An error occurred: {str(e)}")

    def get_activity_feed(self, candidate_id: int) -> Dict[str, Any]:
        """
        Get a candidate's activity feed.
        
        Args:
            candidate_id: The ID of the candidate
            
        Returns:
            Dict containing the activity feed data
            
        Raises:
            GreenhouseAPIError: If the API request fails
        """
        return self._make_request('GET', f'candidates/{candidate_id}/activity_feed') 