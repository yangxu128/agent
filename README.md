# AI 智能体对话平台

一个类似豆包的 AI 智能体对话平台，支持多智能体角色切换、流式对话、JWT 用户认证等功能。

## 技术栈

### 后端
- **框架**: FastAPI
- **AI 引擎**: LangChain V1.0
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **认证**: JWT

### 前端
- **框架**: React 18 + TypeScript
- **UI**: TailwindCSS
- **状态管理**: Zustand

## 项目结构

```
.
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── core/           # 核心模块 (认证、安全)
│   │   ├── models/         # 数据库模型
│   │   ├── schemas/        # Pydantic 模型
│   │   └── services/       # 业务逻辑
│   ├── agents/             # LangChain 智能体
│   │   ├── base.py         # 基础智能体类
│   │   ├── factory.py      # 智能体工厂
│   │   └── presets/        # 预设智能体
│   └── requirements.txt
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── components/    # 组件
│   │   ├── pages/         # 页面
│   │   ├── services/      # API 服务
│   │   ├── stores/        # 状态管理
│   │   └── types/         # 类型定义
│   └── package.json
└── start.sh               # 启动脚本
```

## 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- OpenAI API Key

### 配置

1. 复制环境变量文件：
```bash
cp backend/.env.example backend/.env
```

2. 编辑 `backend/.env`，配置你的 OpenAI API Key：
```env
OPENAI_API_KEY=your-openai-api-key
```

### 启动

#### 方式一：使用启动脚本
```bash
chmod +x start.sh
./start.sh
```

#### 方式二：分别启动

后端：
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

前端：
```bash
cd frontend
npm install
npm run dev
```

### 访问
- 前端: http://localhost:3000
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 默认管理员账号
- 用户名: `admin`
- 密码: `admin123`
- 邮箱: `admin@example.com`

可在 `.env` 文件中修改管理员账号配置：
```env
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
ADMIN_EMAIL=admin@example.com
```

## 功能特性

- 用户注册登录 (JWT 认证)
- 预设智能体：通用助手、翻译官、程序员、作家、教师
- 自定义智能体创建
- 流式对话 (SSE)
- 对话历史管理
- 深色/浅色主题切换
- 响应式设计

## API 接口

### 认证
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户
- `POST /api/auth/admin` - 创建管理员账号 (需要管理员权限)

### 智能体
- `GET /api/agents` - 获取智能体列表
- `POST /api/agents` - 创建自定义智能体
- `PUT /api/agents/{id}` - 更新智能体
- `DELETE /api/agents/{id}` - 删除智能体

### 对话
- `GET /api/conversations` - 获取对话列表
- `POST /api/conversations` - 创建新对话
- `POST /api/conversations/stream` - 流式对话 (SSE)
- `DELETE /api/conversations/{id}` - 删除对话
