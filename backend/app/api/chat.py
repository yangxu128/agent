from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.chat import (
    ConversationCreate, ConversationResponse, ConversationWithMessages,
    ConversationListResponse, ChatStreamRequest
)
from app.services import chat_service, agent_service
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.conversation import MessageRole
from agents.factory import AgentFactory
from typing import List
from uuid import UUID
import json

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=List[ConversationListResponse])
async def get_conversations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversations = await chat_service.get_conversations(db, current_user.id)
    return conversations


@router.get("/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = await chat_service.get_conversation(db, conversation_id, current_user.id)
    return conversation


@router.post("", response_model=ConversationResponse, status_code=201)
async def create_conversation(
    conversation_data: ConversationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = await chat_service.create_conversation(db, conversation_data, current_user.id)
    return conversation


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await chat_service.delete_conversation(db, conversation_id, current_user.id)
    return None


@router.post("/stream")
async def chat_stream(
    request: ChatStreamRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = await chat_service.get_conversation(db, request.conversation_id, current_user.id)
    
    agent = await agent_service.get_agent(db, conversation.agent_id, current_user.id)
    
    await chat_service.save_message(db, request.conversation_id, MessageRole.USER, request.message)
    
    history = await chat_service.get_conversation_history(db, request.conversation_id, current_user.id)
    
    chat_agent = AgentFactory.create_agent_from_config({
        "name": agent.name,
        "system_prompt": agent.system_prompt
    })
    
    async def generate():
        full_response = ""
        try:
            async for chunk in chat_agent.stream(request.message, history[:-1]):
                full_response += chunk
                data = json.dumps({"content": chunk}, ensure_ascii=False)
                yield f"data: {data}\n\n"
            
            await chat_service.save_message(
                db, request.conversation_id, MessageRole.ASSISTANT, full_response
            )
            
            yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
