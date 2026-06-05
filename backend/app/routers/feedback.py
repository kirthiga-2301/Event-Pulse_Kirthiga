"""Feedback router - MongoDB Beanie based feedback."""

from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.models.feedback_model import Feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])


class FeedbackCreate(BaseModel):
    event_id: int | None = None
    session_id: int | None = None
    registration_id: int | None = None
    rating: int = Field(..., ge=1, le=5)
    comment: str | None = None


class FeedbackUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    comment: str | None = None


@router.post("/")
async def create_feedback(feedback: FeedbackCreate):
    new_feedback = Feedback(
        event_id=feedback.event_id,
        session_id=feedback.session_id,
        registration_id=feedback.registration_id,
        rating=feedback.rating,
        comment=feedback.comment
    )

    await new_feedback.insert()

    return {
        "message": "Feedback saved in MongoDB successfully",
        "feedback_id": str(new_feedback.id),
        "feedback": new_feedback
    }


@router.get("/")
async def get_feedbacks():
    feedbacks = await Feedback.find_all().to_list()

    return {
        "total": len(feedbacks),
        "feedbacks": feedbacks
    }


@router.get("/{feedback_id}")
async def get_feedback(feedback_id: str):
    feedback = await Feedback.get(feedback_id)

    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    return feedback


@router.put("/{feedback_id}")
async def update_feedback(feedback_id: str, data: FeedbackUpdate):
    feedback = await Feedback.get(feedback_id)

    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    update_data = data.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(feedback, key, value)

    feedback.updated_at = datetime.utcnow()

    await feedback.save()

    return {
        "message": "Feedback updated successfully",
        "feedback": feedback
    }


@router.delete("/{feedback_id}")
async def delete_feedback(feedback_id: str):
    feedback = await Feedback.get(feedback_id)

    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")

    await feedback.delete()

    return {"message": "Feedback deleted successfully"}