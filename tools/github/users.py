from typing import Dict, Any, List
from .client import GitHubClient
from agents import function_tool

client = GitHubClient()

@function_tool
def get_user(username: str) -> Dict[str, Any]:
    """Retrieve GitHub user information."""
    return client.request("GET", f"/users/{username}")

@function_tool
def search_users(query: str, per_page: int = 30) -> List[Dict[str, Any]]:
    """Search GitHub users."""
    params = {"q": query, "per_page": per_page}
    data = client.request("GET", "/search/users", params=params)
    return data.get("items", [])

@function_tool
def list_user_repos(username: str, per_page: int = 30) -> List[Dict[str, Any]]:
    """List public repositories for a user."""
    params = {"per_page": per_page}
    return client.request("GET", f"/users/{username}/repos", params=params)
