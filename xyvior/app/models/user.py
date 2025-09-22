from pydantic import BaseModel, Field
from typing import List
from uuid import UUID, uuid4
import datetime

class User(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    username: str # For simplicity, we'll use a unique username for now
    interests: List[str] = []
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

class UserProfile(BaseModel):
    user_id: UUID
    learning_history: List[UUID] = [] # List of lesson IDs
    knowledge_graph: dict = {} # A graph representing the user's knowledge
    preferences: dict = {
        "difficulty": "medium",
        "content_type": ["text", "quiz"]
    }
