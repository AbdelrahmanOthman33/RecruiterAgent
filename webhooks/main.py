from fastapi import FastAPI
from typing import Dict

app = FastAPI(title="Recruiter Webhooks")

@app.post("/webhooks/{tool}/{event}")
async def handle_webhook(tool: str, event: str, payload: Dict):
    """Generic webhook endpoint for all tools."""
    # In a real application we'd process the payload. For now just log it.
    print(f"Received webhook for {tool} - {event}: {payload}")
    return {"status": "received"}
