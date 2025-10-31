"""
预制件核心逻辑模块 - Jina AI Web Search & Fetch

这个预制件集成了 Jina AI 的两个核心功能：
1. web_search: 使用 Jina Search API 进行网络搜索
2. web_fetch: 使用 Jina Reader API 获取网页内容

所有暴露给 AI 的函数都必须在此文件中定义。
"""

import os

import requests


def web_search(query: str, top_k: int = 5) -> dict:
    """
    使用 Jina AI 进行网络搜索

    通过 Jina Search API (s.jina.ai) 搜索互联网内容，返回相关网页的标题、URL、描述等信息。

    Args:
        query: 搜索查询字符串
        top_k: 返回结果数量，默认为 5，范围 1-20

    Returns:
        包含搜索结果的字典，格式如下：
        {
            "success": True/False,
            "results": [
                {
                    "title": "网页标题",
                    "url": "网页URL",
                    "description": "网页描述",
                    "content": "网页内容摘要"
                },
                ...
            ],
            "total_results": 搜索结果总数,
            "tokens_used": API调用消耗的token数
        }
        失败时返回：
        {
            "success": False,
            "error": "错误信息",
            "error_code": "错误代码"
        }

    Examples:
        >>> web_search(query="Jina AI", top_k=3)
        {
            "success": True,
            "results": [...],
            "total_results": 3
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

        if not query or not isinstance(query, str) or not query.strip():
            return {
                "success": False,
                "error": "query 参数必须是非空字符串",
                "error_code": "INVALID_QUERY"
            }

        if not isinstance(top_k, int) or top_k < 1 or top_k > 20:
            return {
                "success": False,
                "error": "top_k 参数必须是 1-20 之间的整数",
                "error_code": "INVALID_TOP_K"
            }

        url = f"https://s.jina.ai/?q={query}"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}",
            "X-Respond-With": "no-content"
        }

        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 401:
            return {
                "success": False,
                "error": "API 密钥无效或已过期",
                "error_code": "INVALID_API_KEY"
            }

        if response.status_code != 200:
            return {
                "success": False,
                "error": f"API 请求失败: HTTP {response.status_code}",
                "error_code": "API_REQUEST_FAILED",
                "status_code": response.status_code
            }

        data = response.json()

        if data.get("code") != 200:
            return {
                "success": False,
                "error": f"API 返回错误: {data.get('status')}",
                "error_code": "API_ERROR"
            }

        results = data.get("data", [])[:top_k]

        formatted_results = []
        for item in results:
            formatted_results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "description": item.get("description", ""),
                "content": item.get("content", "")
            })

        total_tokens = data.get("meta", {}).get("usage", {}).get("tokens", 0)

        return {
            "success": True,
            "results": formatted_results,
            "total_results": len(formatted_results),
            "tokens_used": total_tokens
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
            "error_code": "NETWORK_ERROR"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "error_code": "UNEXPECTED_ERROR"
        }


def web_fetch(url: str) -> dict:
    """
    使用 Jina AI Reader 获取网页内容

    通过 Jina Reader API (r.jina.ai) 获取指定 URL 的网页内容，支持自动提取标题、正文、元数据等。

    Args:
        url: 要获取内容的网页 URL，必须是完整的 HTTP/HTTPS URL

    Returns:
        包含网页内容的字典，格式如下：
        {
            "success": True/False,
            "title": "网页标题",
            "url": "网页URL",
            "description": "网页描述",
            "content": "网页正文内容（Markdown格式）",
            "published_time": "发布时间",
            "metadata": {
                "lang": "语言",
                "viewport": "视口设置",
                ...
            },
            "tokens_used": API调用消耗的token数
        }
        失败时返回：
        {
            "success": False,
            "error": "错误信息",
            "error_code": "错误代码"
        }

    Examples:
        >>> web_fetch(url="https://www.example.com")
        {
            "success": True,
            "title": "Example Domain",
            "content": "..."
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

        if not url or not isinstance(url, str) or not url.strip():
            return {
                "success": False,
                "error": "url 参数必须是非空字符串",
                "error_code": "INVALID_URL"
            }

        if not url.startswith(('http://', 'https://')):
            return {
                "success": False,
                "error": "url 必须是完整的 HTTP/HTTPS URL",
                "error_code": "INVALID_URL_SCHEME"
            }

        reader_url = f"https://r.jina.ai/{url}"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

        response = requests.get(reader_url, headers=headers, timeout=30)

        if response.status_code == 401:
            return {
                "success": False,
                "error": "API 密钥无效或已过期",
                "error_code": "INVALID_API_KEY"
            }

        if response.status_code != 200:
            return {
                "success": False,
                "error": f"API 请求失败: HTTP {response.status_code}",
                "error_code": "API_REQUEST_FAILED",
                "status_code": response.status_code
            }

        data = response.json()

        if data.get("code") != 200:
            return {
                "success": False,
                "error": f"API 返回错误: {data.get('status')}",
                "error_code": "API_ERROR"
            }

        page_data = data.get("data", {})
        total_tokens = page_data.get("usage", {}).get("tokens", 0)

        return {
            "success": True,
            "title": page_data.get("title", ""),
            "url": page_data.get("url", url),
            "description": page_data.get("description", ""),
            "content": page_data.get("content", ""),
            "published_time": page_data.get("publishedTime", ""),
            "metadata": page_data.get("metadata", {}),
            "warning": page_data.get("warning", ""),
            "tokens_used": total_tokens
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
            "error_code": "NETWORK_ERROR"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "error_code": "UNEXPECTED_ERROR"
        }
