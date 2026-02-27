from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.api import auth, agents, chat
from app.services.agent_service import init_preset_agents
from app.services.auth_service import init_admin_user
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    from app.database import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        await init_admin_user(db)
        await init_preset_agents(db)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI 智能体对话平台 API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(chat.router, prefix="/api")


@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME}", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
