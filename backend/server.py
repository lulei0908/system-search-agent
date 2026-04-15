# -*- coding: utf-8 -*-
"""FastAPI 服务 - 将 AgentScope 智能体封装为 API 服务"""

import asyncio
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from agentscope.pipeline import stream_printing_messages
from agentscope_runtime.engine.app import AgentApp
from agentscope_runtime.engine.schemas.agent_schemas import AgentRequest

from agent import create_system_search_agent

# 加载环境变量
load_dotenv()

# 创建 FastAPI 应用
app = FastAPI(title="System Search Agent API", version="1.0.0")

# 配置 CORS，允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境建议指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 请求和响应模型
class QueryRequest(BaseModel):
    """查询请求"""
    message: str
    session_id: str = "default"


class QueryResponse(BaseModel):
    """查询响应"""
    session_id: str
    message: str


# 全局智能体实例
_system_agent = None


def get_agent():
    """获取或创建智能体实例"""
    global _system_agent
    if _system_agent is None:
        _system_agent = create_system_search_agent()
    return _system_agent


# 使用 AgentScope Runtime 的 AgentApp
agent_app = AgentApp(
    app_name="SystemSearchAgent",
    app_description="系统查询智能体 API 服务",
)


@agent_app.query(framework="agentscope")
async def query_agent(
    self,
    msgs,
    request: AgentRequest = None,
    **kwargs,
):
    """
    处理查询请求的核心函数。
    使用 stream_printing_messages 实现流式输出。
    """
    assert kwargs is not None, "kwargs is required for query_func"

    session_id = request.session_id if request else "default"
    user_id = request.user_id if request else "anonymous"

    agent = get_agent()

    # 处理消息流
    msg = None
    async for item in agent.run(msgs):
        msg = item
        yield item, item.is_final if hasattr(item, 'is_final') else False


@agent_app.route("/health", methods=["GET"])
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "service": "SystemSearchAgent"}


# 将 AgentApp 的路由合并到 FastAPI
@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "System Search Agent",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "ok"}


@app.post("/query")
async def query(request: QueryRequest):
    """
    简单的非流式查询接口。

    Args:
        request: 查询请求，包含消息和会话ID

    Returns:
        查询响应
    """
    agent = get_agent()

    # 构建消息
    from agentscope.message import Msg
    user_msg = Msg(
        name="user",
        role="user",
        content=request.message,
    )

    # 运行智能体
    response = ""
    async for item in agent.run([user_msg]):
        if hasattr(item, 'content'):
            response = item.content

    return QueryResponse(
        session_id=request.session_id,
        message=response
    )


# 主程序入口
if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info",
    )
