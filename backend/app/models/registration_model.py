"""Registration model for SQLAlchemy ORM."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from app.database.postgres import Base


class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    attendee_name = Column(String(255), nullable=False)
    attendee_email = Column(String(255), nullable=False, index=True)
    phone = Column(String(20))
    company = Column(String(255))
    designation = Column(String(255))
    registration_code = Column(String(20), unique=True, index=True)  # Code for check-in
    status = Column(String(50), default="registered")  # registered, checked_in, cancelled
    is_checked_in = Column(Boolean, default=False)
    checked_in_at = Column(DateTime)
    payment_status = Column(String(50), default="pending")  # pending, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    event = relationship("Event", back_populates="registrations")
    checkins = relationship("CheckIn", back_populates="registration", cascade="all, delete-orphan")
    feedback_list = relationship("Feedback", back_populates="registration", cascade="all, delete-orphan")
