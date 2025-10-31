"""
预制件模块导出

这个文件定义了预制件对外暴露的函数列表。
"""

from .main import webfetch, websearch

__all__ = [
    "websearch",
    "webfetch",
]
