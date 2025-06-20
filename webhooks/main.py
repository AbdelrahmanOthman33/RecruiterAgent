from fastapi import FastAPI
from backend.middleware.cache_headers import CacheHeadersMiddleware
from typing import Dict
import logging
from log_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Recruiter Webhooks")
app.add_middleware(CacheHeadersMiddleware)

@app.post("/webhooks/{tool}/{event}")
async def handle_webhook(tool: str, event: str, payload: Dict):
    """Generic webhook endpoint for all tools."""
    # In a real application we'd process the payload. For now just log it.
    logger.info("Received webhook for %s - %s: %s", tool, event, payload)
    return {"status": "received"}
