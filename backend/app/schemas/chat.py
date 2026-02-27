from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional, List
from enum import Enum


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class MessageBase(BaseModel):
    content: str = Field(..., min_length=1)


class MessageCreate(MessageBase):
    role: MessageRole = MessageRole.USER


class MessageResponse(MessageBase):
    id: UUID
    conversation_id: UUID
    role: MessageRole
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    agent_id: UUID


class ConversationCreate(ConversationBase):
    pass


class ConversationUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)


class ConversationResponse(ConversationBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationWithMessages(ConversationResponse):
    messages: List[MessageResponse] = []


class ChatRequest(BaseModel):
    conversation_id: UUID
    message: str = Field(..., min_length=1)


class ChatStreamRequest(BaseModel):
    conversation_id: UUID
    message: str = Field(..., min_length=1)


class ConversationListResponse(BaseModel):
    id: UUID
    title: Optional[str]
    agent_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
