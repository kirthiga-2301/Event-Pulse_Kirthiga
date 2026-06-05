"""Feedback model for MongoDB using Beanie."""

from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field


class Feedback(Document):
    event_id: Optional[int] = None
    session_id: Optional[int] = None
    registration_id: Optional[int] = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "feedback"