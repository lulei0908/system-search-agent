# -*- coding: utf-8 -*-
"""AgentScope 智能体定义"""

import os
from dotenv import load_dotenv

from agentscope.agent import ReActAgent
from agentscope.formatter import OpenAIFormatter
from agentscope.model import OpenAIChatModel
from agentscope.tool import Toolkit
from agentscope.memory import InMemoryMemory

from system_tool import search_system, SEARCH_SYSTEM_TOOL_SCHEMA

# 加载环境变量
load_dotenv()


def create_system_search_agent():
    """
    创建系统查询智能体。

    Returns:
        ReActAgent: 配置好的智能体实例
    """
    # 创建工具集
    toolkit = Toolkit()
    # 注册系统查询工具
    toolkit.register_tool_function(
        search_system,
        schema=SEARCH_SYSTEM_TOOL_SCHEMA
    )

    # 创建模型实例
    model = OpenAIChatModel(
        model_name=os.getenv("MODEL_NAME", "qwen-turbo"),
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
        stream=True,
    )

    # 创建格式化器
    formatter = OpenAIFormatter()

    # 系统提示词
    sys_prompt = """你是一个专业的系统查询助手，帮助用户通过关键词查询系统信息。

你的职责：
1. 理解用户的查询需求，提取关键词
2. 使用 search_system 工具查询系统数据
3. 根据查询结果，用清晰易懂的语言回答用户
4. 如果查询结果为空或不完整，礼貌地告知用户

注意事项：
- 如果用户的问题不明确，可以询问更多细节
- 保持回答简洁、专业、有帮助
- 不要编造查询结果中没有的信息
"""

    # 创建 ReAct 智能体
    agent = ReActAgent(
        name="SystemSearchAgent",
        sys_prompt=sys_prompt,
        model=model,
        formatter=formatter,
        toolkit=toolkit,
        memory=InMemoryMemory(),
        max_iters=5,  # 最大迭代次数
    )

    return agent
