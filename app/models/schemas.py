from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class EventInput(BaseModel):
    description: str = Field(..., min_length=3)


class EventAnalysisResponse(BaseModel):
    topics: List[str]


class ConversationRequest(BaseModel):
    description: str = Field(..., min_length=3)
    interests: List[str] = Field(..., min_length=1)
    bio_text: str = ""


class ConversationResponse(BaseModel):
    session_id: int
    topics: List[str]
    suggestions: List[str]


class FactCheckRequest(BaseModel):
    query: str = Field(..., min_length=2)
    session_id: Optional[int] = None


class FactCheckResponse(BaseModel):
    query: str
    summary: str
    status: str
    source_url: str


class FeedbackRequest(BaseModel):
    suggestion: str = Field(..., min_length=1)
    action: str = Field(..., pattern="^(like|dislike)$")


class FeedbackResponse(BaseModel):
    suggestion: str
    action: str
    timestamp: datetime


class HistoryItem(BaseModel):
    session_id: int
    timestamp: datetime
    description: str
    interests: List[str]
    topics: List[str]
    suggestions: List[str]


class LogItem(BaseModel):
    log_id: int
    session_id: Optional[int]
    action_type: str
    payload_json: str
    timestamp: datetime
