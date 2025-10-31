"""
预制件核心逻辑模块

Jina AI 网络搜索和内容获取预制件
提供两个核心功能：
1. websearch: 使用 Jina AI 搜索 API 进行网络搜索
2. webfetch: 使用 Jina AI Reader API 读取网页内容
"""

import os
from typing import Any, Dict
from urllib.parse import quote, quote_plus

import requests


def websearch(query: str, limit: int = 5) -> Dict[str, Any]:
    """
    使用 Jina AI 搜索 API 进行网络搜索

    通过 Jina AI 的搜索 API 执行网络搜索，返回结构化的搜索结果。
    支持多语言和多模态搜索。

    Args:
        query: 搜索查询字符串
        limit: 返回结果的最大数量，默认为 5

    Returns:
        包含搜索结果的字典，格式如下：
        {
            "success": True/False,
            "results": [
                {
                    "title": "页面标题",
                    "url": "页面URL",
                    "description": "页面描述",
                    "content": "页面内容片段",
                    "usage": {"tokens": 1429}
                },
                ...
            ],
            "total_tokens": 总Token使用量,
            "result_count": 结果数量
        }

    Examples:
        >>> websearch(query="Jina AI", limit=3)
        {
            "success": True,
            "results": [...],
            "total_tokens": 10000,
            "result_count": 3
        }
    """
    try:
        api_key = os.environ.get('JINA_API_KEY')

        if not api_key:
            return {
                "success": False,
                "error": "未配置 JINA_API_KEY，请在平台上配置该密钥",
                "error_code": "MISSING_API_KEY"
            }

        if not query or not isinstance(query, str):
            return {
                "success": False,
                "error": "query 参数必须是非空字符串",
                "error_code": "INVALID_QUERY"
            }

        if not isinstance(limit, int) or limit <= 0:
            return {
                "success": False,
                "error": "limit 参数必须是大于 0 的整数",
                "error_code": "INVALID_LIMIT"
            }

        encoded_query = quote_plus(query)
        url = f"https://s.jina.ai/?q={encoded_query}"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}",
            "X-Respond-With": "no-content"
        }

        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        data = response.json()

        if data.get("code") != 200:
            return {
                "success": False,
                "error": f"Jina AI API 返回错误: {data.get('status')}",
                "error_code": "API_ERROR"
            }

        results = data.get("data", [])[:limit]
        total_tokens = data.get("meta", {}).get("usage", {}).get("tokens", 0)

        return {
            "success": True,
            "results": results,
            "total_tokens": total_tokens,
            "result_count": len(results)
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "请求超时，请稍后重试",
            "error_code": "TIMEOUT"
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"网络请求失败: {str(e)}",
            "error_code": "REQUEST_ERROR"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "error_code": "UNEXPECTED_ERROR"
        }


def webfetch(url: str) -> Dict[str, Any]:
    """
    使用 Jina AI Reader API 读取网页内容

    通过 Jina AI 的 Reader API 获取网页的结构化内容，
    包括标题、描述、正文内容、发布时间等信息。

    Args:
        url: 要读取的网页 URL

    Returns:
        包含网页内容的字典，格式如下：
        {
            "success": True/False,
            "title": "页面标题",
            "description": "页面描述",
            "url": "页面URL",
            "content": "页面正文内容（Markdown格式）",
            "published_time": "发布时间",
            "metadata": {
                "lang": "语言代码",
                "viewport": "视口设置"
            },
            "tokens": Token使用量
        }

    Examples:
        >>> webfetch(url="https://www.example.com")
        {
            "success": True,
            "title": "Example Domain",
            "content": "This domain is for...",
            ...
        }
    """
    try:
        api_key = os.environ.get('JINA_API_KEY')

        if not api_key:
            return {
                "success": False,
                "error": "未配置 JINA_API_KEY，请在平台上配置该密钥",
                "error_code": "MISSING_API_KEY"
            }

        if not url or not isinstance(url, str):
            return {
                "success": False,
                "error": "url 参数必须是非空字符串",
                "error_code": "INVALID_URL"
            }

        if not url.startswith(("http://", "https://")):
            return {
                "success": False,
                "error": "url 必须以 http:// 或 https:// 开头",
                "error_code": "INVALID_URL_SCHEME"
            }

        encoded_url = quote(url, safe=":/")
        jina_url = f"https://r.jina.ai/{encoded_url}"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

        response = requests.get(jina_url, headers=headers, timeout=30)
        response.raise_for_status()

        data = response.json()

        if data.get("code") != 200:
            return {
                "success": False,
                "error": f"Jina AI API 返回错误: {data.get('status')}",
                "error_code": "API_ERROR"
            }

        page_data = data.get("data", {})
        tokens = page_data.get("usage", {}).get("tokens", 0)

        return {
            "success": True,
            "title": page_data.get("title", ""),
            "description": page_data.get("description", ""),
            "url": page_data.get("url", url),
            "content": page_data.get("content", ""),
            "published_time": page_data.get("publishedTime", ""),
            "metadata": page_data.get("metadata", {}),
            "warning": page_data.get("warning", ""),
            "tokens": tokens
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "请求超时，请稍后重试",
            "error_code": "TIMEOUT"
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"网络请求失败: {str(e)}",
            "error_code": "REQUEST_ERROR"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "error_code": "UNEXPECTED_ERROR"
        }
