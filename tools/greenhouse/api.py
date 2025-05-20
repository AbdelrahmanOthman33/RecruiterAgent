"""Wrapper functions for Greenhouse Harvest API."""
from typing import Any, Dict

import requests

from .config import API_BASE_URL, get_api_key
from agents import function_tool


def _auth() -> tuple:
    key = get_api_key()
    return key, ''  # HTTP Basic with API key as username

@function_tool
def get_jobs() -> Any:
    """Retrieve list of jobs."""
    resp = requests.get(f"{API_BASE_URL}/jobs", auth=_auth())
    resp.raise_for_status()
    return resp.json()

@function_tool
def get_job(job_id: int) -> Any:
    """Retrieve a single job by ID."""
    resp = requests.get(f"{API_BASE_URL}/jobs/{job_id}", auth=_auth())
    resp.raise_for_status()
    return resp.json()

@function_tool
def list_candidates() -> Any:
    """List candidates."""
    resp = requests.get(f"{API_BASE_URL}/candidates", auth=_auth())
    resp.raise_for_status()
    return resp.json()

@function_tool
def create_candidate(payload: Dict[str, Any]) -> Any:
    """Create a candidate using the provided payload."""
    resp = requests.post(
        f"{API_BASE_URL}/candidates",
        json=payload,
        auth=_auth(),
    )
    resp.raise_for_status()
    return resp.json()

@function_tool
def schedule_interview(payload: Dict[str, Any]) -> Any:
    """Schedule an interview using the provided payload."""
    resp = requests.post(
        f"{API_BASE_URL}/scheduled_interviews",
        json=payload,
        auth=_auth(),
    )
    resp.raise_for_status()
    return resp.json()

@function_tool
def create_job_post(job_id: int, payload: Dict[str, Any]) -> Any:
    """Create a job post for a given job ID."""
    resp = requests.post(
        f"{API_BASE_URL}/jobs/{job_id}/job_posts",
        json=payload,
        auth=_auth(),
    )
    resp.raise_for_status()
    return resp.json()

@function_tool
def list_prospects() -> Any:
    """List prospects."""
    resp = requests.get(f"{API_BASE_URL}/prospects", auth=_auth())
    resp.raise_for_status()
    return resp.json()

@function_tool
def list_applications() -> Any:
    """List candidate applications."""
    resp = requests.get(f"{API_BASE_URL}/applications", auth=_auth())
    resp.raise_for_status()
    return resp.json()
