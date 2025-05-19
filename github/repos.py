from typing import Dict, Any, List
from .client import GitHubClient

client = GitHubClient()

def get_repo(owner: str, repo: str) -> Dict[str, Any]:
    """Get repository details."""
    return client.request("GET", f"/repos/{owner}/{repo}")

def list_repo_issues(owner: str, repo: str, state: str = "open") -> List[Dict[str, Any]]:
    """List issues for a repository."""
    params = {"state": state}
    return client.request("GET", f"/repos/{owner}/{repo}/issues", params=params)

def list_repo_contents(owner: str, repo: str, path: str = "") -> List[Dict[str, Any]]:
    """List contents of a repository path."""
    endpoint = f"/repos/{owner}/{repo}/contents/{path}" if path else f"/repos/{owner}/{repo}/contents"
    return client.request("GET", endpoint)
