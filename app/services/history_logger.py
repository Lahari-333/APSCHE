import json

from sqlalchemy.orm import Session

from app.models.database import EventContext, GeneratedStarter, LogEntry, NetworkingSession, UserProfile


def log_conversation(
    db: Session,
    description: str,
    interests: list[str],
    topics: list[str],
    suggestions: list[str],
    prompt: str,
    bio_text: str = "",
) -> NetworkingSession:
    user = UserProfile(bio_text=bio_text, current_event_cache=description)
    event = EventContext(event_description=description, analyzed_themes=json.dumps(topics))
    db.add_all([user, event])
    db.flush()

    session = NetworkingSession(user_id=user.user_id, event_id=event.event_id)
    db.add(session)
    db.flush()

    for suggestion in suggestions:
        db.add(
            GeneratedStarter(
                session_id=session.session_id,
                starter_text=suggestion,
                context_prompt_used=prompt,
            )
        )

    payload = {
        "description": description,
        "interests": interests,
        "topics": topics,
        "suggestions": suggestions,
    }
    db.add(
        LogEntry(
            session_id=session.session_id,
            action_type="generate_conversation",
            payload_json=json.dumps(payload),
        )
    )
    db.commit()
    db.refresh(session)
    return session


def load_history(db: Session, limit: int = 20) -> list[dict]:
    sessions = (
        db.query(NetworkingSession)
        .order_by(NetworkingSession.session_timestamp.desc())
        .limit(limit)
        .all()
    )
    history = []
    for session in sessions:
        history.append(
            {
                "session_id": session.session_id,
                "timestamp": session.session_timestamp,
                "description": session.event.event_description,
                "interests": _extract_interests(session.logs),
                "topics": json.loads(session.event.analyzed_themes or "[]"),
                "suggestions": [starter.starter_text for starter in session.starters],
            }
        )
    return history


def _extract_interests(logs) -> list[str]:
    for log in logs:
        if log.action_type == "generate_conversation":
            try:
                return json.loads(log.payload_json).get("interests", [])
            except json.JSONDecodeError:
                return []
    return []
