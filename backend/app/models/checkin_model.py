"""Check-in model for SQLAlchemy ORM."""

from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from app.database.postgres import Base


class CheckIn(Base):
    __tablename__ = "checkins"

    id = Column(Integer, primary_key=True, index=True)
    registration_id = Column(Integer, ForeignKey("registrations.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    checkin_type = Column(String(50), default="session")  # registration, session
    timestamp = Column(DateTime, default=datetime.utcnow)
    location = Column(String(255))
    device_id = Column(String(100))  # For tracking which device performed check-in

    # Relationships
    registration = relationship("Registration", back_populates="checkins")
    session = relationship("Session", back_populates="checkins")
