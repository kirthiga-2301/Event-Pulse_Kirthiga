"""Session model for SQLAlchemy ORM."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from app.database.postgres import Base


class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    speaker_id = Column(Integer, ForeignKey("speakers.id"))
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    location = Column(String(255))
    capacity = Column(Integer)
    current_attendees = Column(Integer, default=0)
    session_code = Column(String(20), unique=True, index=True)  # Code-based attendance
    status = Column(String(50), default="scheduled")  # scheduled, ongoing, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    event = relationship("Event", back_populates="sessions")
    speaker = relationship("Speaker", back_populates="sessions")
    checkins = relationship("CheckIn", back_populates="session", cascade="all, delete-orphan")
    feedback_list = relationship("Feedback", back_populates="session", cascade="all, delete-orphan")
