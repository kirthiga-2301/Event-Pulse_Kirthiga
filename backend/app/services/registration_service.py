"""Registration service for business logic."""

import random
import string
from sqlalchemy.orm import Session
from app.models.registration_model import Registration
from app.models.event_model import Event
from app.schemas.registration_schema import RegistrationCreate, RegistrationUpdate
from datetime import datetime


class RegistrationService:
    @staticmethod
    def generate_registration_code(length: int = 8) -> str:
        """Generate a unique registration code."""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

    @staticmethod
    def create_registration(db: Session, registration: RegistrationCreate) -> Registration:
        """Create a new registration."""
        # Check if event exists and has capacity
        event = db.query(Event).filter(Event.id == registration.event_id).first()
        if not event:
            return None

        if event.max_attendees and event.current_attendees >= event.max_attendees:
            return None  # Event is full

        # Create registration with unique code
        db_registration = Registration(
            **registration.dict(),
            registration_code=RegistrationService.generate_registration_code()
        )

        # Update event attendee count
        event.current_attendees += 1

        db.add(db_registration)
        db.add(event)
        db.commit()
        db.refresh(db_registration)
        return db_registration

    @staticmethod
    def get_registration(db: Session, registration_id: int) -> Registration:
        """Get registration by ID."""
        return db.query(Registration).filter(Registration.id == registration_id).first()

    @staticmethod
    def get_registrations_by_event(db: Session, event_id: int, skip: int = 0, limit: int = 10):
        """Get all registrations for an event."""
        return (
            db.query(Registration)
            .filter(Registration.event_id == event_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_registrations_by_email(db: Session, email: str):
        """Get registrations by attendee email."""
        return db.query(Registration).filter(Registration.attendee_email == email).all()

    @staticmethod
    def update_registration(db: Session, registration_id: int, reg_data: RegistrationUpdate) -> Registration:
        """Update registration details."""
        db_reg = db.query(Registration).filter(Registration.id == registration_id).first()
        if not db_reg:
            return None

        update_data = reg_data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_reg, key, value)

        db_reg.updated_at = datetime.utcnow()
        db.add(db_reg)
        db.commit()
        db.refresh(db_reg)
        return db_reg

    @staticmethod
    def check_in_registration(db: Session, registration_id: int) -> Registration:
        """Check in a registration for an event."""
        db_reg = db.query(Registration).filter(Registration.id == registration_id).first()
        if not db_reg:
            return None

        db_reg.is_checked_in = True
        db_reg.checked_in_at = datetime.utcnow()
        db_reg.status = "checked_in"

        db.add(db_reg)
        db.commit()
        db.refresh(db_reg)
        return db_reg

    @staticmethod
    def cancel_registration(db: Session, registration_id: int) -> bool:
        """Cancel a registration."""
        db_reg = db.query(Registration).filter(Registration.id == registration_id).first()
        if not db_reg:
            return False

        # Update event attendee count
        event = db.query(Event).filter(Event.id == db_reg.event_id).first()
        if event and event.current_attendees > 0:
            event.current_attendees -= 1

        db_reg.status = "cancelled"
        db.add(db_reg)
        db.add(event)
        db.commit()
        return True

    @staticmethod
    def get_event_registrations_stats(db: Session, event_id: int):
        """Get registration statistics for an event."""
        total = db.query(Registration).filter(Registration.event_id == event_id).count()
        checked_in = db.query(Registration).filter(
            Registration.event_id == event_id,
            Registration.is_checked_in == True
        ).count()

        return {
            "event_id": event_id,
            "total_registrations": total,
            "checked_in_count": checked_in,
            "checked_in_rate": (checked_in / total * 100) if total > 0 else 0,
        }
