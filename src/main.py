"""
预制件核心逻辑模块

这是一个集成 Jina API 的预制件，提供网络搜索和 URL 内容获取功能。
所有暴露给 AI 的函数都必须在此文件中定义。

📁 文件路径约定（重要！）：
- 输入文件路径：data/inputs/{files.key}/
  例如：manifest 中 files.input → data/inputs/input/
  例如：manifest 中 files.video → data/inputs/video/
- 输出文件：data/outputs/
- Gateway 自动下载文件到 inputs，自动上传 outputs 中的文件

⚠️ 常见错误：
- ❌ 错误：DATA_INPUTS = Path("data/inputs")
- ✅ 正确：DATA_INPUTS = Path("data/inputs/input")  # 如果 manifest 中 key 是 "input"

📖 完整开发指南请查看：PREFAB_GUIDE.md

🌊 流式函数说明：
- 使用生成器函数（yield）实现流式返回
- 在 manifest 中设置 "streaming": true
- 适用于实时输出、进度报告、大数据处理等场景
"""

import os

import requests


def websearch(query: str) -> dict:
    """
    使用 Jina AI 进行网络搜索

    这个函数通过 Jina AI 的搜索 API 执行网络搜索，返回相关的搜索结果。

    Args:
        query: 搜索关键词

    Returns:
        包含搜索结果的字典

    Examples:
        >>> websearch(query="Jina AI")
        {
            'success': True,
            'query': 'Jina AI',
            'results': [
                {
                    'title': 'Jina AI - Your Search Foundation, Supercharged.',
                    'url': 'https://jina.ai/',
                    'description': 'Best-in-class embeddings, rerankers, web reader...',
                    'content': '',
                    'usage': {'tokens': 1429}
                }
            ],
            'total_tokens': 10000
        }
    """
    try:
        # 获取 API Key
        api_key = os.environ.get('JINA_API_KEY')

        if not api_key:
            return {
                "success": False,
                "error": "未配置 JINA_API_KEY，请在平台上配置该密钥",
                "error_code": "MISSING_API_KEY"
            }

        # 验证参数
        if not query or not isinstance(query, str):
            return {
                "success": False,
                "error": "query 参数必须是非空字符串",
                "error_code": "INVALID_QUERY"
            }

        # 构建 Jina 搜索请求
        url = "https://s.jina.ai/"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}",
            "X-Respond-With": "no-content"
        }
        params = {"q": query}

        # 发送请求
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()

        # 验证响应格式
        if data.get("code") != 200:
            return {
                "success": False,
                "error": f"搜索 API 返回错误: {data.get('status', 'Unknown error')}",
                "error_code": "API_ERROR"
            }

        # 返回搜索结果
        return {
            "success": True,
            "query": query,
            "results": data.get("data", []),
            "total_tokens": data.get("meta", {}).get("usage", {}).get("tokens", 0)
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


def webfetch(url: str) -> dict:
    """
    使用 Jina AI 获取网页内容

    这个函数通过 Jina AI 的网页读取 API 获取指定 URL 的内容，提取正文信息。

    Args:
        url: 要获取内容的网页 URL

    Returns:
        包含网页内容的字典

    Examples:
        >>> webfetch(url="https://www.example.com")
        {
            'success': True,
            'url': 'https://www.example.com/',
            'title': 'Example Domain',
            'description': '',
            'content': 'This domain is for use in documentation examples...',
            'published_time': 'Thu, 09 Oct 2025 16:42:02 GMT',
            'metadata': {'lang': 'en', 'viewport': 'width=device-width, initial-scale=1'},
            'tokens': 29
        }
    """
    try:
        # 获取 API Key
        api_key = os.environ.get('JINA_API_KEY')

        if not api_key:
            return {
                "success": False,
                "error": "未配置 JINA_API_KEY，请在平台上配置该密钥",
                "error_code": "MISSING_API_KEY"
            }

        # 验证参数
        if not url or not isinstance(url, str):
            return {
                "success": False,
                "error": "url 参数必须是非空字符串",
                "error_code": "INVALID_URL"
            }

        # 基本的 URL 格式验证
        if not (url.startswith('http://') or url.startswith('https://')):
            return {
                "success": False,
                "error": "url 必须以 http:// 或 https:// 开头",
                "error_code": "INVALID_URL_FORMAT"
            }

        # 构建 Jina 网页读取请求
        jina_url = f"https://r.jina.ai/{url}"
        headers = {
            'Accept': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }

        # 发送请求
        response = requests.get(jina_url, headers=headers, timeout=30)
        response.raise_for_status()

        data = response.json()

        # 验证响应格式
        if data.get("code") != 200:
            return {
                "success": False,
                "error": f"网页读取 API 返回错误: {data.get('status', 'Unknown error')}",
                "error_code": "API_ERROR"
            }

        # 提取网页数据
        page_data = data.get("data", {})
        metadata = page_data.get("metadata", {})

        # 返回网页内容
        return {
            "success": True,
            "url": page_data.get("url", url),
            "title": page_data.get("title", ""),
            "description": page_data.get("description", ""),
            "content": page_data.get("content", ""),
            "published_time": page_data.get("publishedTime", ""),
            "metadata": metadata,
            "tokens": page_data.get("usage", {}).get("tokens", 0)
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
