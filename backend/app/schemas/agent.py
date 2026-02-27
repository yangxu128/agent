from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional


class AgentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    system_prompt: str = Field(..., min_length=1)
    avatar: Optional[str] = None


class AgentCreate(AgentBase):
    pass


class AgentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    system_prompt: Optional[str] = Field(None, min_length=1)
    avatar: Optional[str] = None


class AgentResponse(AgentBase):
    id: UUID
    is_preset: bool
    creator_id: Optional[UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    avatar: Optional[str]
    is_preset: bool

    class Config:
        from_attributes = True
