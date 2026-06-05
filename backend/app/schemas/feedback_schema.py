"""Feedback schema for request/response validation."""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class FeedbackBase(BaseModel):
    session_id: int
    registration_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackCreate(FeedbackBase):
    pass


class FeedbackUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class FeedbackSchema(FeedbackBase):
    id: int
    event_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
