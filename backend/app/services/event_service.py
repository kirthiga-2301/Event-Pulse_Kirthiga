"""Event service for business logic."""

from sqlalchemy.orm import Session
from app.models.event_model import Event
from app.schemas.event_schema import EventCreate, EventUpdate
from datetime import datetime


class EventService:
    @staticmethod
    def create_event(db: Session, event: EventCreate) -> Event:
        """Create a new event."""
        db_event = Event(**event.dict())
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event

    @staticmethod
    def get_event(db: Session, event_id: int) -> Event:
        """Get event by ID."""
        return db.query(Event).filter(Event.id == event_id).first()

    @staticmethod
    def get_all_events(db: Session, skip: int = 0, limit: int = 10):
        """Get all active events with pagination."""
        return (
            db.query(Event)
            .filter(Event.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update_event(db: Session, event_id: int, event_data: EventUpdate) -> Event:
        """Update event details."""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        if not db_event:
            return None

        update_data = event_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_event, key, value)

        db_event.updated_at = datetime.utcnow()
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        return db_event

    @staticmethod
    def delete_event(db: Session, event_id: int) -> bool:
        """Soft delete event."""
        db_event = db.query(Event).filter(Event.id == event_id).first()
        if not db_event:
            return False

        db_event.is_active = False
        db.add(db_event)
        db.commit()
        return True

    @staticmethod
    def get_event_stats(db: Session, event_id: int):
        """Get event statistics."""
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            return None

        return {
            "event_id": event.id,
            "title": event.title,
            "total_registrations": event.current_attendees,
            "max_capacity": event.max_attendees,
            "occupancy_rate": (
                (event.current_attendees / event.max_attendees * 100)
                if event.max_attendees
                else 0
            ),
            "status": event.status,
        }
