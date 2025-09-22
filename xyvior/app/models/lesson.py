from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID, uuid4
import datetime

class Lesson(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    topic: str
    content: str
    content_type: str = "text"  # Can be "text", "quiz", "video"
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    tags: List[str] = []
    difficulty: str = "easy" # easy, medium, hard

class LessonInteraction(BaseModel):
    lesson_id: UUID
    user_id: UUID
    interaction_type: str # e.g., 'view', 'like', 'share', 'deep_dive'
    duration_ms: Optional[int] = None # Time spent on the lesson
    timestamp: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

class ConversationMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

class Conversation(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    lesson_id: UUID
    user_id: UUID
    messages: List[ConversationMessage] = []
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
