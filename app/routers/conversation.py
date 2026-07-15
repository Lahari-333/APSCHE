from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.database import LogEntry, WikipediaFactCheck
from app.models.schemas import (
    ConversationRequest,
    ConversationResponse,
    EventAnalysisResponse,
    EventInput,
    FactCheckRequest,
    FactCheckResponse,
    FeedbackRequest,
    FeedbackResponse,
    HistoryItem,
    LogItem,
)
from app.services import event_analyzer, fact_checker, feedback_logger, history_logger, topic_generator


router = APIRouter()


@router.post("/analyze-event", response_model=EventAnalysisResponse)
def analyze_event(data: EventInput):
    themes = event_analyzer.extract_event_themes(data.description)
    return EventAnalysisResponse(topics=themes)


@router.post("/generate-conversation", response_model=ConversationResponse)
def generate_conversation(data: ConversationRequest, db: Session = Depends(get_db)):
    themes = event_analyzer.extract_event_themes(data.description)
    prompt = topic_generator.build_prompt(themes, data.interests, data.bio_text)
    suggestions = topic_generator.generate_topics(themes, data.interests, data.bio_text)
    session = history_logger.log_conversation(
        db=db,
        description=data.description,
        interests=data.interests,
        topics=themes,
        suggestions=suggestions,
        prompt=prompt,
        bio_text=data.bio_text,
    )
    return ConversationResponse(session_id=session.session_id, topics=themes, suggestions=suggestions)


@router.post("/fact-check", response_model=FactCheckResponse)
def fact_check(data: FactCheckRequest, db: Session = Depends(get_db)):
    result = fact_checker.fact_check(data.query)
    db.add(
        WikipediaFactCheck(
            session_id=data.session_id,
            verified_query_text=data.query,
            verification_status=result["status"],
            wikipedia_source_url=result["source_url"],
            summary=result["summary"],
        )
    )
    db.add(
        LogEntry(
            session_id=data.session_id,
            action_type="fact_check",
            payload_json=result["summary"],
        )
    )
    db.commit()
    return FactCheckResponse(**result)


@router.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(data: FeedbackRequest, db: Session = Depends(get_db)):
    entry = feedback_logger.log_feedback(db, data.suggestion, data.action)
    return FeedbackResponse(suggestion=entry.suggestion, action=entry.action, timestamp=entry.timestamp)


@router.get("/history", response_model=list[HistoryItem])
def get_history(db: Session = Depends(get_db)):
    return history_logger.load_history(db)


@router.get("/feedback", response_model=list[FeedbackResponse])
def get_feedback(db: Session = Depends(get_db)):
    entries = feedback_logger.get_feedback(db)
    return [
        FeedbackResponse(suggestion=entry.suggestion, action=entry.action, timestamp=entry.timestamp)
        for entry in entries
    ]


@router.get("/logs", response_model=list[LogItem])
def get_logs(db: Session = Depends(get_db)):
    logs = db.query(LogEntry).order_by(LogEntry.timestamp.desc()).limit(50).all()
    return [
        LogItem(
            log_id=log.log_id,
            session_id=log.session_id,
            action_type=log.action_type,
            payload_json=log.payload_json,
            timestamp=log.timestamp,
        )
        for log in logs
    ]
