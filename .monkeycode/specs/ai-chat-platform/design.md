# AI 智能体对话平台 - 技术设计文档

Feature Name: ai-chat-platform
Updated: 2026-02-27

## 描述

基于 FastAPI + LangChain V1.0 构建的 AI 智能体对话平台，支持多智能体角色切换、流式对话、JWT 用户认证、对话历史管理等功能。

## 架构

```mermaid
graph TB
    subgraph Frontend
        UI[Web UI - React/Vue]
        WS[WebSocket/SSE Client]
    end
    
    subgraph Backend
        API[FastAPI Server]
        AUTH[Auth Module - JWT]
        AGENT[Agent Manager - LangChain]
        CHAT[Chat Service]
    end
    
    subgraph Storage
        DB[(PostgreSQL/SQLite)]
        REDIS[(Redis - Cache)]
    end
    
    subgraph AI
        LLM[LLM Provider - OpenAI/其他]
    end
    
    UI --> WS
    WS --> API
    API --> AUTH
    API --> AGENT
    API --> CHAT
    AGENT --> LLM
    CHAT --> DB
    AUTH --> DB
    API --> REDIS
```

## 技术栈

### 后端
- **框架**: FastAPI 0.109+
- **AI 引擎**: LangChain V1.0
- **数据库**: PostgreSQL / SQLite (开发环境)
- **缓存**: Redis (可选)
- **认证**: JWT (python-jose)
- **ORM**: SQLAlchemy 2.0

### 前端
- **框架**: React 18 / Vue 3
- **UI 组件**: TailwindCSS + shadcn/ui
- **状态管理**: Zustand / Pinia
- **HTTP 客户端**: Axios

## 项目结构

```
project/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # SQLAlchemy 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── agent.py
│   │   │   └── conversation.py
│   │   ├── schemas/             # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── agent.py
│   │   │   └── chat.py
│   │   ├── api/                 # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── agents.py
│   │   │   └── chat.py
│   │   ├── services/            # 业务逻辑
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── agent_service.py
│   │   │   └── chat_service.py
│   │   └── core/                # 核心模块
│   │       ├── __init__.py
│   │       ├── security.py      # JWT 处理
│   │       └── dependencies.py  # 依赖注入
│   ├── agents/                  # LangChain 智能体
│   │   ├── __init__.py
│   │   ├── base.py              # 基础智能体类
│   │   ├── presets/             # 预设智能体
│   │   │   ├── assistant.py
│   │   │   ├── translator.py
│   │   │   ├── programmer.py
│   │   │   ├── writer.py
│   │   │   └── teacher.py
│   │   └── factory.py           # 智能体工厂
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── stores/
│   │   └── utils/
│   ├── package.json
│   └── vite.config.ts
└── .monkeycode/
    └── specs/
        └── ai-chat-platform/
```

## 组件和接口

### API 接口设计

#### 认证模块

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/auth/register | 用户注册 |
| POST | /api/auth/login | 用户登录 |
| POST | /api/auth/refresh | 刷新 Token |
| GET | /api/auth/me | 获取当前用户信息 |

#### 智能体模块

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/agents | 获取智能体列表 |
| GET | /api/agents/{id} | 获取智能体详情 |
| POST | /api/agents | 创建自定义智能体 |
| PUT | /api/agents/{id} | 更新智能体 |
| DELETE | /api/agents/{id} | 删除智能体 |

#### 对话模块

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/conversations | 获取对话列表 |
| GET | /api/conversations/{id} | 获取对话详情 |
| POST | /api/conversations | 创建新对话 |
| DELETE | /api/conversations/{id} | 删除对话 |
| POST | /api/chat/stream | 流式对话 (SSE) |

### LangChain 智能体设计

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

class BaseAgent:
    def __init__(self, name: str, system_prompt: str, llm_config: dict):
        self.name = name
        self.system_prompt = system_prompt
        self.llm = ChatOpenAI(**llm_config)
        self.chain = self._build_chain()
    
    def _build_chain(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{input}")
        ])
        return prompt | self.llm | StrOutputParser()
    
    async def stream(self, message: str, history: list):
        async for chunk in self.chain.astream({"input": message}):
            yield chunk
```

## 数据模型

### User (用户)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | UUID | 主键 |
| username | String(50) | 用户名，唯一 |
| email | String(100) | 邮箱，唯一 |
| hashed_password | String | 加密密码 |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |

### Agent (智能体)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | UUID | 主键 |
| name | String(100) | 智能体名称 |
| description | Text | 描述 |
| system_prompt | Text | 系统提示词 |
| avatar | String | 头像 URL |
| is_preset | Boolean | 是否预设 |
| creator_id | UUID | 创建者 ID (可为空表示预设) |
| created_at | DateTime | 创建时间 |

### Conversation (对话会话)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | UUID | 主键 |
| title | String(200) | 对话标题 |
| user_id | UUID | 用户 ID |
| agent_id | UUID | 智能体 ID |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |

### Message (消息)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | UUID | 主键 |
| conversation_id | UUID | 对话 ID |
| role | Enum | user/assistant |
| content | Text | 消息内容 |
| created_at | DateTime | 创建时间 |

## 正确性属性

1. **认证安全**: 所有 API 请求必须携带有效 JWT Token（登录/注册除外）
2. **数据隔离**: 用户只能访问自己的对话和自定义智能体
3. **流式响应**: 对话接口必须支持 SSE 流式返回
4. **错误处理**: 所有 API 必须返回标准错误格式

## 错误处理

### 标准错误响应格式

```json
{
  "error": {
    "code": "AUTH_TOKEN_EXPIRED",
    "message": "Token has expired",
    "details": {}
  }
}
```

### 错误码定义

| 错误码 | HTTP 状态码 | 描述 |
|--------|-------------|------|
| AUTH_INVALID_CREDENTIALS | 401 | 用户名或密码错误 |
| AUTH_TOKEN_EXPIRED | 401 | Token 已过期 |
| AUTH_TOKEN_INVALID | 401 | Token 无效 |
| AGENT_NOT_FOUND | 404 | 智能体不存在 |
| CONVERSATION_NOT_FOUND | 404 | 对话不存在 |
| PERMISSION_DENIED | 403 | 无权限访问 |
| VALIDATION_ERROR | 422 | 请求参数验证失败 |

## 测试策略

### 单元测试
- 认证模块：JWT 生成/验证、密码加密
- 智能体工厂：智能体创建逻辑
- 服务层：各 Service 方法测试

### 集成测试
- API 端点测试：使用 TestClient
- 数据库操作测试：使用内存数据库

### E2E 测试
- 用户注册登录流程
- 完整对话流程

## 部署配置

### 环境变量

```env
# App
APP_NAME=AI Chat Platform
DEBUG=true
SECRET_KEY=your-secret-key

# Database
DATABASE_URL=postgresql://user:pass@localhost/db
# DATABASE_URL=sqlite:///./app.db (开发环境)

# Redis (可选)
REDIS_URL=redis://localhost:6379

# JWT
JWT_SECRET_KEY=your-jwt-secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# LLM
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o-mini
```

## 参考资料

[^1]: FastAPI Documentation - https://fastapi.tiangolo.com/
[^2]: LangChain Documentation - https://python.langchain.com/
[^3]: SQLAlchemy 2.0 Documentation - https://docs.sqlalchemy.org/en/20/
