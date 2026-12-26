from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: int | None = None
    previous_interaction_id: str | None = None


class ChatResponse(BaseModel):
    reply: str
    interaction_id: str
    conversation_id: int


class ConversationCreate(BaseModel):
    title: str = Field(default="New Chat", min_length=1, max_length=200)


class ConversationUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class MessageRead(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    interaction_id: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationRead(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationDetail(ConversationRead):
    messages: list[MessageRead] = []