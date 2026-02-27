from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.conversation import Conversation, Message, MessageRole
from app.schemas.chat import ConversationCreate, MessageCreate
from fastapi import HTTPException, status
from typing import List, Optional
from uuid import UUID


async def get_conversations(db: AsyncSession, user_id: UUID) -> List[Conversation]:
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
    )
    return result.scalars().all()


async def get_conversation(db: AsyncSession, conversation_id: UUID, user_id: UUID) -> Conversation:
    result = await db.execute(
        select(Conversation)
        .options(selectinload(Conversation.messages))
        .where(Conversation.id == conversation_id, Conversation.user_id == user_id)
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "CONVERSATION_NOT_FOUND", "message": "Conversation not found"}
        )
    
    return conversation


async def create_conversation(db: AsyncSession, conversation_data: ConversationCreate, user_id: UUID) -> Conversation:
    conversation = Conversation(
        title=conversation_data.title or "新对话",
        user_id=user_id,
        agent_id=conversation_data.agent_id
    )
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    return conversation


async def delete_conversation(db: AsyncSession, conversation_id: UUID, user_id: UUID) -> None:
    conversation = await get_conversation(db, conversation_id, user_id)
    await db.delete(conversation)
    await db.commit()


async def get_messages(db: AsyncSession, conversation_id: UUID, user_id: UUID) -> List[Message]:
    conversation = await get_conversation(db, conversation_id, user_id)
    return conversation.messages


async def save_message(db: AsyncSession, conversation_id: UUID, role: MessageRole, content: str) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


async def get_conversation_history(db: AsyncSession, conversation_id: UUID, user_id: UUID) -> List[dict]:
    messages = await get_messages(db, conversation_id, user_id)
    return [
        {"role": msg.role.value, "content": msg.content}
        for msg in sorted(messages, key=lambda x: x.created_at)
    ]
