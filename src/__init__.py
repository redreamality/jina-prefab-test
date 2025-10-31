"""
预制件模块导出

这个文件定义了预制件对外暴露的函数列表。
"""

from .main import web_fetch, web_search

__all__ = [
    "web_search",
    "web_fetch",
]
