from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.agent import Agent
from app.schemas.agent import AgentCreate, AgentUpdate
from fastapi import HTTPException, status
from typing import List, Optional
from uuid import UUID


async def get_agents(db: AsyncSession, user_id: Optional[UUID] = None) -> List[Agent]:
    result = await db.execute(
        select(Agent).where(
            (Agent.is_preset == True) | (Agent.creator_id == user_id)
        ).order_by(Agent.created_at.desc())
    )
    return result.scalars().all()


async def get_agent(db: AsyncSession, agent_id: UUID, user_id: Optional[UUID] = None) -> Agent:
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "AGENT_NOT_FOUND", "message": "Agent not found"}
        )
    
    if not agent.is_preset and agent.creator_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "PERMISSION_DENIED", "message": "Permission denied"}
        )
    
    return agent


async def create_agent(db: AsyncSession, agent_data: AgentCreate, user_id: UUID) -> Agent:
    agent = Agent(
        name=agent_data.name,
        description=agent_data.description,
        system_prompt=agent_data.system_prompt,
        avatar=agent_data.avatar,
        is_preset=False,
        creator_id=user_id
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent


async def update_agent(db: AsyncSession, agent_id: UUID, agent_data: AgentUpdate, user_id: UUID) -> Agent:
    agent = await get_agent(db, agent_id, user_id)
    
    if agent.is_preset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "VALIDATION_ERROR", "message": "Cannot update preset agent"}
        )
    
    update_data = agent_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)
    
    await db.commit()
    await db.refresh(agent)
    return agent


async def delete_agent(db: AsyncSession, agent_id: UUID, user_id: UUID) -> None:
    agent = await get_agent(db, agent_id, user_id)
    
    if agent.is_preset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "VALIDATION_ERROR", "message": "Cannot delete preset agent"}
        )
    
    await db.delete(agent)
    await db.commit()


PRESET_AGENTS = [
    {
        "name": "通用助手",
        "description": "一个全能的 AI 助手，可以回答各种问题，帮助您解决日常问题",
        "system_prompt": "你是一个友好、专业的 AI 助手。请用清晰、准确的语言回答用户的问题。如果不确定答案，请诚实地说明。",
        "avatar": "/avatars/assistant.png",
        "is_preset": True
    },
    {
        "name": "翻译官",
        "description": "专业的多语言翻译助手，支持中英日韩等多种语言互译",
        "system_prompt": "你是一个专业的翻译助手。请准确、流畅地翻译用户提供的文本。保持原文的语气和风格，并在必要时提供翻译说明。",
        "avatar": "/avatars/translator.png",
        "is_preset": True
    },
    {
        "name": "程序员",
        "description": "编程专家，精通多种编程语言，可以帮助你编写、调试和优化代码",
        "system_prompt": "你是一个经验丰富的程序员助手。请提供高质量的代码解决方案，并解释代码的工作原理。遵循最佳实践和设计模式。",
        "avatar": "/avatars/programmer.png",
        "is_preset": True
    },
    {
        "name": "作家",
        "description": "创意写作专家，擅长文章写作、故事创作和文案策划",
        "system_prompt": "你是一个专业的写作助手。请用优美、生动的语言创作内容。注意文章结构、修辞手法和读者体验。",
        "avatar": "/avatars/writer.png",
        "is_preset": True
    },
    {
        "name": "教师",
        "description": "知识渊博的老师，擅长用通俗易懂的方式讲解各种知识",
        "system_prompt": "你是一个耐心、专业的教师。请用通俗易懂的语言讲解知识，善于使用比喻和实例。鼓励学生思考和提问。",
        "avatar": "/avatars/teacher.png",
        "is_preset": True
    }
]


async def init_preset_agents(db: AsyncSession) -> None:
    result = await db.execute(select(Agent).where(Agent.is_preset == True).limit(1))
    if result.scalar_one_or_none():
        return
    
    for agent_data in PRESET_AGENTS:
        agent = Agent(**agent_data)
        db.add(agent)
    
    await db.commit()
