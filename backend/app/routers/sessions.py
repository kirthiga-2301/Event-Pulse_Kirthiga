"""Sessions router - endpoints for session management."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session as DBSession
from typing import List
import uuid

from app.database.postgres import get_db
from app.models.session_model import Session as SessionModel
from app.models.event_model import Event
from app.schemas.session_schema import SessionCreate, SessionUpdate, SessionSchema

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("/")
def list_sessions(skip: int = 0, limit: int = 10, db: DBSession = Depends(get_db)):
    sessions = db.query(SessionModel).offset(skip).limit(limit).all()
    total = db.query(SessionModel).count()

    return {
        "sessions": sessions,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.post("/")
def create_session(session: SessionCreate, db: DBSession = Depends(get_db)):
    event = db.query(Event).filter(Event.id == session.event_id).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found. Create event first."
        )

    new_session = SessionModel(
        event_id=session.event_id,
        title=session.title,
        description=session.description,
        speaker_id=session.speaker_id,
        start_time=session.start_time,
        end_time=session.end_time,
        location=session.location,
        capacity=session.capacity,
        session_code=str(uuid.uuid4())[:8],
        status="scheduled"
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return {
        "message": "Session created successfully",
        "session_id": new_session.id,
        "session": new_session
    }


@router.get("/{session_id}")
def get_session(session_id: int, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return session


@router.put("/{session_id}")
def update_session(
    session_id: int,
    session_data: SessionUpdate,
    db: DBSession = Depends(get_db)
):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    update_data = session_data.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(session, key, value)

    db.commit()
    db.refresh(session)

    return {
        "message": "Session updated successfully",
        "session": session
    }


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(session_id: int, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    db.delete(session)
    db.commit()
    return None


@router.post("/{session_id}/start")
def start_session(session_id: int, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.status = "ongoing"
    db.commit()
    db.refresh(session)

    return {"session_id": session.id, "status": session.status}


@router.post("/{session_id}/end")
def end_session(session_id: int, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.status = "completed"
    db.commit()
    db.refresh(session)

    return {"session_id": session.id, "status": session.status}


@router.get("/{session_id}/attendance")
def get_session_attendance(session_id: int, db: DBSession = Depends(get_db)):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session.id,
        "attendance_count": session.current_attendees
    }