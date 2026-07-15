from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id = Column(Integer, primary_key=True, index=True)
    bio_text = Column(Text, default="")
    current_event_cache = Column(Text, default="")

    sessions = relationship("NetworkingSession", back_populates="user")


class EventContext(Base):
    __tablename__ = "event_contexts"

    event_id = Column(Integer, primary_key=True, index=True)
    event_description = Column(Text, nullable=False)
    analyzed_themes = Column(Text, default="")

    sessions = relationship("NetworkingSession", back_populates="event")


class NetworkingSession(Base):
    __tablename__ = "networking_sessions"

    session_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_profiles.user_id"), nullable=False)
    event_id = Column(Integer, ForeignKey("event_contexts.event_id"), nullable=False)
    session_timestamp = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)

    user = relationship("UserProfile", back_populates="sessions")
    event = relationship("EventContext", back_populates="sessions")
    starters = relationship("GeneratedStarter", back_populates="session")
    fact_checks = relationship("WikipediaFactCheck", back_populates="session")
    logs = relationship("LogEntry", back_populates="session")


class GeneratedStarter(Base):
    __tablename__ = "generated_starters"

    starter_id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("networking_sessions.session_id"), nullable=False)
    starter_text = Column(Text, nullable=False)
    context_prompt_used = Column(Text, nullable=False)

    session = relationship("NetworkingSession", back_populates="starters")


class WikipediaFactCheck(Base):
    __tablename__ = "wikipedia_fact_checks"

    fact_check_id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("networking_sessions.session_id"), nullable=True)
    verified_query_text = Column(String(255), nullable=False)
    verification_status = Column(String(50), default="unknown")
    wikipedia_source_url = Column(Text, default="")
    summary = Column(Text, default="")

    session = relationship("NetworkingSession", back_populates="fact_checks")


class LogEntry(Base):
    __tablename__ = "log_entries"

    log_id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("networking_sessions.session_id"), nullable=True)
    action_type = Column(String(100), nullable=False)
    payload_json = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)

    session = relationship("NetworkingSession", back_populates="logs")


class FeedbackEntry(Base):
    __tablename__ = "feedback_entries"

    feedback_id = Column(Integer, primary_key=True, index=True)
    suggestion = Column(Text, nullable=False)
    action = Column(String(20), nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(UTC), nullable=False)
