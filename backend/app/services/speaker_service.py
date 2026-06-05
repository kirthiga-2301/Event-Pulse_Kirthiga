"""Speaker service for business logic."""

from sqlalchemy.orm import Session
from app.models.speaker_model import Speaker
from app.schemas.speaker_schema import SpeakerCreate, SpeakerUpdate
from datetime import datetime


class SpeakerService:
    @staticmethod
    def create_speaker(db: Session, speaker: SpeakerCreate) -> Speaker:
        """Create a new speaker."""
        db_speaker = Speaker(**speaker.dict())
        db.add(db_speaker)
        db.commit()
        db.refresh(db_speaker)
        return db_speaker

    @staticmethod
    def get_speaker(db: Session, speaker_id: int) -> Speaker:
        """Get speaker by ID."""
        return db.query(Speaker).filter(Speaker.id == speaker_id).first()

    @staticmethod
    def get_speaker_by_email(db: Session, email: str) -> Speaker:
        """Get speaker by email."""
        return db.query(Speaker).filter(Speaker.email == email).first()

    @staticmethod
    def get_all_speakers(db: Session, skip: int = 0, limit: int = 10):
        """Get all active speakers."""
        return (
            db.query(Speaker)
            .filter(Speaker.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update_speaker(db: Session, speaker_id: int, speaker_data: SpeakerUpdate) -> Speaker:
        """Update speaker details."""
        db_speaker = db.query(Speaker).filter(Speaker.id == speaker_id).first()
        if not db_speaker:
            return None

        update_data = speaker_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_speaker, key, value)

        db_speaker.updated_at = datetime.utcnow()
        db.add(db_speaker)
        db.commit()
        db.refresh(db_speaker)
        return db_speaker

    @staticmethod
    def delete_speaker(db: Session, speaker_id: int) -> bool:
        """Soft delete speaker."""
        db_speaker = db.query(Speaker).filter(Speaker.id == speaker_id).first()
        if not db_speaker:
            return False

        db_speaker.is_active = False
        db.add(db_speaker)
        db.commit()
        return True

    @staticmethod
    def get_speaker_sessions(db: Session, speaker_id: int):
        """Get all sessions for a speaker."""
        speaker = db.query(Speaker).filter(Speaker.id == speaker_id).first()
        if not speaker:
            return None

        return {
            "speaker_id": speaker.id,
            "name": speaker.name,
            "email": speaker.email,
            "bio": speaker.bio,
            "sessions_count": len(speaker.sessions),
            "sessions": [
                {"id": s.id, "title": s.title, "event_id": s.event_id}
                for s in speaker.sessions
            ]
        }
