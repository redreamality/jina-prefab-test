# 🌐 Jina AI Web Search & Fetch 预制件

[![Build and Release](https://github.com/your-org/jina-web-prefab/actions/workflows/build-and-release.yml/badge.svg)](https://github.com/your-org/jina-web-prefab/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![uv](https://img.shields.io/badge/managed%20by-uv-F67909.svg)](https://github.com/astral-sh/uv)

> **使用 Jina AI 进行网络搜索和网页内容获取的预制件**

## 📋 简介

这是一个集成了 [Jina AI](https://jina.ai/) 的预制件，提供两个核心功能：

1. **web_search**: 使用 Jina Search API 进行网络搜索
2. **web_fetch**: 使用 Jina Reader API 获取网页内容

### 核心特性

- 🔍 **智能搜索**: 通过 Jina Search API 快速搜索互联网内容
- 📄 **内容提取**: 自动提取网页标题、正文、元数据
- 🎯 **高质量结果**: 返回结构化的搜索结果和网页内容
- 🚀 **简单易用**: 简洁的 API，易于集成
- 🔐 **安全可靠**: 使用 secrets 管理 API 密钥

## 🚀 快速开始

### 前置要求

1. **获取 Jina AI API Key**:
   - 访问 [Jina AI](https://jina.ai/) 注册账号
   - 在控制台中创建新的 API Key
   - 在平台上配置 `JINA_API_KEY` 密钥

2. **Python 环境**: Python 3.11+

### 使用示例

#### 网络搜索

```python
from src.main import web_search

# 搜索关于 Jina AI 的信息，返回前 5 条结果
result = web_search(query="Jina AI", top_k=5)

if result["success"]:
    print(f"找到 {result['total_results']} 条结果")
    for item in result["results"]:
        print(f"标题: {item['title']}")
        print(f"URL: {item['url']}")
        print(f"描述: {item['description']}")
        print("---")
    print(f"消耗 tokens: {result['tokens_used']}")
else:
    print(f"搜索失败: {result['error']}")
```

#### 获取网页内容

```python
from src.main import web_fetch

# 获取指定 URL 的网页内容
result = web_fetch(url="https://jina.ai/")

if result["success"]:
    print(f"标题: {result['title']}")
    print(f"URL: {result['url']}")
    print(f"描述: {result['description']}")
    print(f"内容: {result['content'][:200]}...")  # 显示前 200 字符
    print(f"语言: {result['metadata'].get('lang', 'unknown')}")
    print(f"消耗 tokens: {result['tokens_used']}")
else:
    print(f"获取失败: {result['error']}")
```

## 📚 API 文档

### web_search(query: str, top_k: int = 5) -> dict

使用 Jina AI 进行网络搜索。

**参数**:
- `query` (str, 必需): 搜索查询字符串
- `top_k` (int, 可选): 返回结果数量，范围 1-20，默认 5

**返回值**:
```python
{
    "success": True,
    "results": [
        {
            "title": "网页标题",
            "url": "网页URL",
            "description": "网页描述",
            "content": "网页内容摘要"
        },
        ...
    ],
    "total_results": 5,
    "tokens_used": 1429
}
```

**错误码**:
- `MISSING_API_KEY`: 未配置 JINA_API_KEY
- `INVALID_API_KEY`: API 密钥无效或已过期
- `INVALID_QUERY`: 查询字符串无效
- `INVALID_TOP_K`: top_k 参数超出范围
- `API_REQUEST_FAILED`: API 请求失败
- `API_ERROR`: API 返回错误
- `TIMEOUT`: 请求超时
- `NETWORK_ERROR`: 网络错误
- `UNEXPECTED_ERROR`: 未预期的错误

### web_fetch(url: str) -> dict

使用 Jina AI Reader 获取网页内容。

**参数**:
- `url` (str, 必需): 要获取内容的网页 URL，必须是完整的 HTTP/HTTPS URL

**返回值**:
```python
{
    "success": True,
    "title": "网页标题",
    "url": "网页URL",
    "description": "网页描述",
    "content": "网页正文内容（Markdown格式）",
    "published_time": "发布时间",
    "metadata": {
        "lang": "en",
        "viewport": "width=device-width, initial-scale=1",
        ...
    },
    "warning": "警告信息（如有）",
    "tokens_used": 29
}
```

**错误码**:
- `MISSING_API_KEY`: 未配置 JINA_API_KEY
- `INVALID_API_KEY`: API 密钥无效或已过期
- `INVALID_URL`: URL 参数无效
- `INVALID_URL_SCHEME`: URL 协议必须是 HTTP/HTTPS
- `API_REQUEST_FAILED`: API 请求失败
- `API_ERROR`: API 返回错误
- `TIMEOUT`: 请求超时
- `NETWORK_ERROR`: 网络错误
- `UNEXPECTED_ERROR`: 未预期的错误

## 🛠️ 开发指南

### 安装开发依赖

```bash
# 安装 uv (如果还没有安装)
# Windows: powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh

# 同步依赖
uv sync --dev

# 安装 git hooks
uv run pre-commit install
```

### 运行测试

```bash
# 运行所有测试
uv run pytest tests/ -v

# 运行带覆盖率的测试
uv run pytest tests/ --cov=src --cov-report=term-missing
```

### 代码质量检查

```bash
# Flake8 代码风格检查
uv run flake8 src/ --max-line-length=120

# isort 导入排序
uv run isort src/ tests/

# Manifest 验证
uv run python scripts/validate_manifest.py
```

### 快速验证

运行快速验证脚本检查所有内容：

```bash
uv run python scripts/quick_start.py
```

## 📦 项目结构

```
jina-web-search-fetch/
├── src/
│   ├── __init__.py          # 模块导出
│   └── main.py              # 核心函数（web_search, web_fetch）
├── tests/
│   └── test_main.py         # 单元测试
├── scripts/
│   ├── validate_manifest.py # Manifest 验证
│   ├── version_bump.py      # 版本升级
│   └── quick_start.py       # 快速验证脚本
├── .github/workflows/
│   └── build-and-release.yml # CI/CD 配置
├── prefab-manifest.json     # 函数元数据
├── pyproject.toml          # 项目配置
└── README.md               # 本文档
```

## 🔐 密钥配置

此预制件需要配置 **JINA_API_KEY** 才能正常工作：

1. 访问 [Jina AI](https://jina.ai/) 注册账号
2. 在控制台中创建新的 API Key
3. 在平台上配置 `JINA_API_KEY` 环境变量

## 🧪 测试

项目包含全面的单元测试，覆盖以下场景：

- ✅ API 密钥验证
- ✅ 参数验证
- ✅ 成功的搜索和获取请求
- ✅ 错误处理（无效密钥、网络错误、超时等）
- ✅ 边界条件测试

运行测试查看详细结果：

```bash
uv run pytest tests/ -v
```

## 📄 许可证

本项目采用 [MIT 许可证](LICENSE)。

## 🤝 贡献

欢迎贡献！请查看 [贡献指南](CONTRIBUTING.md) 了解详情。

## 🔗 相关链接

- [Jina AI 官网](https://jina.ai/)
- [Jina AI 文档](https://docs.jina.ai/)
- [预制件开发指南](AGENTS.md)

## ❓ 常见问题

### Q: 如何获取 Jina AI API Key？

访问 [Jina AI](https://jina.ai/) 注册账号，然后在控制台中创建新的 API Key。

### Q: API 调用有限制吗？

是的，Jina AI 的免费套餐有每日调用次数限制。详情请查看 Jina AI 的定价页面。

### Q: 可以搜索中文内容吗？

可以！Jina AI 支持多语言搜索，包括中文。

### Q: 返回的内容格式是什么？

`web_fetch` 返回的内容是 Markdown 格式，便于进一步处理和展示。

### Q: 如何处理超时问题？

预制件已经设置了 30 秒的超时时间。如果遇到超时，会返回 `TIMEOUT` 错误码。

---

**Made with ❤️ by the community**
