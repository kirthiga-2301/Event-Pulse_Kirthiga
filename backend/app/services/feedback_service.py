"""Feedback service for business logic."""

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.feedback_model import Feedback
from app.schemas.feedback_schema import FeedbackCreate, FeedbackUpdate
from datetime import datetime


class FeedbackService:
    @staticmethod
    def create_feedback(db: Session, feedback: FeedbackCreate) -> Feedback:
        """Create feedback for a session or event."""
        db_feedback = Feedback(**feedback.dict())
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        return db_feedback

    @staticmethod
    def get_feedback(db: Session, feedback_id: int) -> Feedback:
        """Get feedback by ID."""
        return db.query(Feedback).filter(Feedback.id == feedback_id).first()

    @staticmethod
    def get_session_feedback(db: Session, session_id: int, skip: int = 0, limit: int = 10):
        """Get all feedback for a session."""
        return (
            db.query(Feedback)
            .filter(Feedback.session_id == session_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_event_feedback(db: Session, event_id: int, skip: int = 0, limit: int = 10):
        """Get all feedback for an event."""
        return (
            db.query(Feedback)
            .filter(Feedback.event_id == event_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update_feedback(db: Session, feedback_id: int, feedback_data: FeedbackUpdate) -> Feedback:
        """Update feedback."""
        db_feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
        if not db_feedback:
            return None

        update_data = feedback_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_feedback, key, value)

        db_feedback.updated_at = datetime.utcnow()
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        return db_feedback

    @staticmethod
    def delete_feedback(db: Session, feedback_id: int) -> bool:
        """Delete feedback."""
        db_feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
        if not db_feedback:
            return False

        db.delete(db_feedback)
        db.commit()
        return True

    @staticmethod
    def get_session_feedback_stats(db: Session, session_id: int):
        """Get feedback statistics for a session."""
        feedback_list = db.query(Feedback).filter(Feedback.session_id == session_id).all()

        if not feedback_list:
            return {
                "session_id": session_id,
                "total_feedback": 0,
                "average_rating": 0,
                "rating_distribution": {},
            }

        avg_rating = sum(f.rating for f in feedback_list) / len(feedback_list)
        rating_dist = {}
        for i in range(1, 6):
            rating_dist[i] = len([f for f in feedback_list if f.rating == i])

        return {
            "session_id": session_id,
            "total_feedback": len(feedback_list),
            "average_rating": round(avg_rating, 2),
            "rating_distribution": rating_dist,
        }

    @staticmethod
    def get_event_feedback_stats(db: Session, event_id: int):
        """Get feedback statistics for an event."""
        feedback_list = db.query(Feedback).filter(Feedback.event_id == event_id).all()

        if not feedback_list:
            return {
                "event_id": event_id,
                "total_feedback": 0,
                "average_rating": 0,
                "rating_distribution": {},
            }

        avg_rating = sum(f.rating for f in feedback_list) / len(feedback_list)
        rating_dist = {}
        for i in range(1, 6):
            rating_dist[i] = len([f for f in feedback_list if f.rating == i])

        return {
            "event_id": event_id,
            "total_feedback": len(feedback_list),
            "average_rating": round(avg_rating, 2),
            "rating_distribution": rating_dist,
        }
