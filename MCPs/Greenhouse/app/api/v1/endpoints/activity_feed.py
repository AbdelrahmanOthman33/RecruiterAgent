from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from app.models.activity_feed import ActivityFeed
from app.services.greenhouse import GreenhouseService
from app.core.exceptions import GreenhouseAPIError

router = APIRouter()

def get_greenhouse_service() -> GreenhouseService:
    return GreenhouseService()

@router.get(
    "/candidates/{candidate_id}/activity_feed",
    response_model=ActivityFeed,
    summary="Get Candidate Activity Feed",
    description="Retrieve the activity feed for a specific candidate, including notes, emails, and activities.",
    responses={
        200: {
            "description": "Successfully retrieved activity feed",
            "content": {
                "application/json": {
                    "example": {
                        "notes": [],
                        "emails": [],
                        "activities": []
                    }
                }
            }
        },
        401: {"description": "Authentication failed"},
        404: {"description": "Candidate not found"},
        429: {"description": "Rate limit exceeded"},
        500: {"description": "Internal server error"}
    }
)
async def get_activity_feed(
    candidate_id: int,
    greenhouse_service: GreenhouseService = Depends(get_greenhouse_service)
) -> Dict[str, Any]:
    """
    Get a candidate's activity feed.
    
    Args:
        candidate_id: The ID of the candidate whose activity feed you want to retrieve
        greenhouse_service: The Greenhouse service instance
        
    Returns:
        The candidate's activity feed including notes, emails, and activities
        
    Raises:
        HTTPException: If the request fails
    """
    try:
        return greenhouse_service.get_activity_feed(candidate_id)
    except GreenhouseAPIError as e:
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=str(e)
        ) 