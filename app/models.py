from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    thread_id: str = Field(..., description="Conversation thread ID")


class ChatResponse(BaseModel):
    answer: str
    businesses: List[Dict[str, Any]] = []
    raw_state: Optional[Dict[str, Any]] = None