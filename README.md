# System Search Agent

一个基于 AgentScope 的系统查询智能体，提供 REST API 服务，前端使用 React + Ant Design X 实现对话界面。

## 项目结构

```
system-search-agent/
├── backend/           # AgentScope 后端
│   ├── agent.py       # 智能体定义
│   ├── server.py      # FastAPI 服务
│   ├── system_tool.py # 系统查询工具
│   ├── requirements.txt
│   └── .env.example
└── frontend/          # React + Ant Design X 前端
    ├── src/
    │   ├── App.jsx
    │   ├── main.jsx
    │   └── index.css
    ├── index.html
    ├── package.json
    └── vite.config.js
```

## 快速开始

### 后端启动

```bash
cd backend
pip install -r requirements.txt
# 复制 .env.example 为 .env 并配置 API Key
cp .env.example .env
# 编辑 .env 文件
python server.py
```

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

## 接口说明

- **后端地址**: http://localhost:8000
- **前端地址**: http://localhost:5173
- **查询接口**: POST /query

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| OPENAI_API_KEY | OpenAI API Key | - |
| OPENAI_BASE_URL | API Base URL | - |
| MODEL_NAME | 模型名称 | qwen-turbo |
| SYSTEM_API_URL | 系统查询接口 | https://bittech.com/system/search |
