from sqlalchemy.orm import Session

from app.models.database import FeedbackEntry


def log_feedback(db: Session, suggestion: str, action: str) -> FeedbackEntry:
    entry = FeedbackEntry(suggestion=suggestion, action=action)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_feedback(db: Session, limit: int = 20) -> list[FeedbackEntry]:
    return db.query(FeedbackEntry).order_by(FeedbackEntry.timestamp.desc()).limit(limit).all()
