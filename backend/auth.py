import os
from fastapi import Depends, HTTPException, status, Request
from google.oauth2 import id_token
from google.auth.transport import requests as grequests
from sqlalchemy.orm import Session
from database.database import get_db_session
from database.crud import get_or_create_user

CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")

async def get_current_user(request: Request, db: Session = Depends(get_db_session)):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing credentials")
    token = auth_header.split("Bearer ")[1]
    try:
        idinfo = id_token.verify_oauth2_token(token, grequests.Request(), CLIENT_ID)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = get_or_create_user(db, idinfo["sub"], idinfo.get("email", ""), idinfo.get("name"), idinfo.get("picture"))
    return user
