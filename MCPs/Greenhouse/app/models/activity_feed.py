from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr

class User(BaseModel):
    id: int = Field(..., description="The user's unique identifier")
    first_name: str = Field(..., description="The user's first name")
    last_name: str = Field(..., description="The user's last name")
    name: str = Field(..., description="The user's full name")
    employee_id: str = Field(..., description="The user's employee ID")

    class Config:
        from_attributes = True

class Note(BaseModel):
    id: int = Field(..., description="The note's unique identifier")
    created_at: datetime = Field(..., description="When the note was created")
    body: str = Field(..., description="The content of the note")
    user: User = Field(..., description="The user who created the note")
    private: bool = Field(..., description="Whether the note is private")
    visibility: str = Field(..., description="The visibility level of the note")

    class Config:
        from_attributes = True

class Email(BaseModel):
    id: int = Field(..., description="The email's unique identifier")
    created_at: datetime = Field(..., description="When the email was sent")
    subject: str = Field(..., description="The email subject")
    body: str = Field(..., description="The email body")
    to: EmailStr = Field(..., description="The recipient's email address")
    from_: EmailStr = Field(..., alias="from", description="The sender's email address")
    cc: Optional[EmailStr] = Field(None, description="CC recipients")
    user: User = Field(..., description="The user who sent the email")

    class Config:
        from_attributes = True

class Activity(BaseModel):
    id: int = Field(..., description="The activity's unique identifier")
    created_at: datetime = Field(..., description="When the activity occurred")
    subject: str = Field(..., description="The activity subject")
    body: str = Field(..., description="The activity description")
    user: User = Field(..., description="The user who performed the activity")

    class Config:
        from_attributes = True

class ActivityFeed(BaseModel):
    notes: List[Note] = Field(default_factory=list, description="List of notes")
    emails: List[Email] = Field(default_factory=list, description="List of emails")
    activities: List[Activity] = Field(default_factory=list, description="List of activities")

    class Config:
        from_attributes = True 