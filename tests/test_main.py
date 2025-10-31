"""
预制件核心函数测试

测试所有暴露给 AI 的函数，确保它们按预期工作。
"""

from unittest.mock import Mock, patch

from src.main import webfetch, websearch


class TestWebSearch:
    """测试网络搜索功能"""

    def test_websearch_success(self, monkeypatch):
        """测试成功搜索"""
        # 设置 API Key
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 模拟 API 响应
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": [
                {
                    "title": "Jina AI - Your Search Foundation, Supercharged.",
                    "url": "https://jina.ai/",
                    "description": (
                        "Best-in-class embeddings, rerankers, web reader, "
                        "deepsearch, small language models."
                    ),
                    "content": "",
                    "usage": {"tokens": 1429}
                }
            ],
            "meta": {"usage": {"tokens": 10000}}
        }
        mock_response.raise_for_status.return_value = None

        with patch('src.main.requests.get', return_value=mock_response):
            result = websearch(query="Jina AI")

        assert result["success"] is True
        assert result["query"] == "Jina AI"
        assert len(result["results"]) == 1
        assert result["results"][0]["title"] == "Jina AI - Your Search Foundation, Supercharged."
        assert result["total_tokens"] == 10000

    def test_websearch_missing_api_key(self, monkeypatch):
        """测试缺少 API Key"""
        # 确保环境变量不存在
        monkeypatch.delenv("JINA_API_KEY", raising=False)

        result = websearch(query="Jina AI")

        assert result["success"] is False
        assert result["error_code"] == "MISSING_API_KEY"

    def test_websearch_invalid_query(self, monkeypatch):
        """测试无效查询"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = websearch(query="")

        assert result["success"] is False
        assert result["error_code"] == "INVALID_QUERY"

    def test_websearch_api_error(self, monkeypatch):
        """测试 API 错误响应"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 模拟 API 错误响应
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 400,
            "status": 40000,
            "data": [],
            "meta": {"usage": {"tokens": 0}}
        }
        mock_response.raise_for_status.return_value = None

        with patch('src.main.requests.get', return_value=mock_response):
            result = websearch(query="Jina AI")

        assert result["success"] is False
        assert result["error_code"] == "API_ERROR"

    def test_websearch_network_error(self, monkeypatch):
        """测试网络错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 模拟网络异常
        with patch('src.main.requests.get', side_effect=Exception("Network error")):
            result = websearch(query="Jina AI")

        assert result["success"] is False
        assert result["error_code"] == "UNEXPECTED_ERROR"


class TestWebFetch:
    """测试网页获取功能"""

    def test_webfetch_success(self, monkeypatch):
        """测试成功获取网页"""
        # 设置 API Key
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 模拟 API 响应
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": {
                "title": "Example Domain",
                "description": "",
                "url": "https://www.example.com/",
                "content": "This domain is for use in documentation examples without needing permission.",
                "publishedTime": "Thu, 09 Oct 2025 16:42:02 GMT",
                "metadata": {"lang": "en", "viewport": "width=device-width, initial-scale=1"},
                "external": {},
                "warning": "This is a cached snapshot of the original page, consider retry with caching opt-out.",
                "usage": {"tokens": 29}
            },
            "meta": {"usage": {"tokens": 29}}
        }
        mock_response.raise_for_status.return_value = None

        with patch('src.main.requests.get', return_value=mock_response):
            result = webfetch(url="https://www.example.com")

        assert result["success"] is True
        assert result["url"] == "https://www.example.com/"
        assert result["title"] == "Example Domain"
        assert result["tokens"] == 29
        assert result["metadata"]["lang"] == "en"

    def test_webfetch_missing_api_key(self, monkeypatch):
        """测试缺少 API Key"""
        # 确保环境变量不存在
        monkeypatch.delenv("JINA_API_KEY", raising=False)

        result = webfetch(url="https://www.example.com")

        assert result["success"] is False
        assert result["error_code"] == "MISSING_API_KEY"

    def test_webfetch_invalid_url(self, monkeypatch):
        """测试无效 URL"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 测试空 URL
        result = webfetch(url="")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL"

        # 测试非字符串 URL
        result = webfetch(url=None)
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL"

    def test_webfetch_invalid_url_format(self, monkeypatch):
        """测试无效 URL 格式"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 测试不以 http/https 开头的 URL
        result = webfetch(url="ftp://example.com")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL_FORMAT"

        result = webfetch(url="www.example.com")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL_FORMAT"

    def test_webfetch_api_error(self, monkeypatch):
        """测试 API 错误响应"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 模拟 API 错误响应
        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 404,
            "status": 40400,
            "data": {},
            "meta": {"usage": {"tokens": 0}}
        }
        mock_response.raise_for_status.return_value = None

        with patch('src.main.requests.get', return_value=mock_response):
            result = webfetch(url="https://www.example.com")

        assert result["success"] is False
        assert result["error_code"] == "API_ERROR"

    def test_webfetch_network_error(self, monkeypatch):
        """测试网络错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        # 模拟网络异常
        with patch('src.main.requests.get', side_effect=Exception("Network error")):
            result = webfetch(url="https://www.example.com")

        assert result["success"] is False
        assert result["error_code"] == "UNEXPECTED_ERROR"
