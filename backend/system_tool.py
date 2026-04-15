# -*- coding: utf-8 -*-
"""系统查询工具 - 封装 bittech.com/system/search 接口"""

import httpx
import os
import json

# 系统查询接口地址
SYSTEM_API_URL = os.getenv("SYSTEM_API_URL", "https://bittech.com/system/search")


async def search_system(keyword: str) -> str:
    """
    通过关键词查询系统信息。

    Args:
        keyword: 查询关键词，用于搜索系统中的相关信息

    Returns:
        查询结果的 JSON 字符串，包含匹配的系统信息
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                SYSTEM_API_URL,
                params={"keyword": keyword}
            )
            response.raise_for_status()
            result = response.json()
            return json.dumps(result, ensure_ascii=False, indent=2)
    except httpx.HTTPStatusError as e:
        return json.dumps({
            "error": f"接口请求失败，状态码: {e.response.status_code}",
            "detail": str(e)
        }, ensure_ascii=False)
    except httpx.RequestError as e:
        return json.dumps({
            "error": "网络请求异常",
            "detail": str(e)
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "error": "查询过程中发生异常",
            "detail": str(e)
        }, ensure_ascii=False)


# 工具的 JSON Schema 描述（供 Agent 识别调用）
SEARCH_SYSTEM_TOOL_SCHEMA = {
    "name": "search_system",
    "description": "通过关键词查询系统信息。当用户询问系统相关问题时，使用此工具搜索系统数据。",
    "parameters": {
        "type": "object",
        "properties": {
            "keyword": {
                "type": "string",
                "description": "查询关键词，用于搜索系统中的相关信息"
            }
        },
        "required": ["keyword"]
    }
}
