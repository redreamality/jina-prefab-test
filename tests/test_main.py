"""
预制件核心函数测试

测试 Jina AI WebSearch 和 Reader API 的集成功能
"""

from unittest.mock import Mock, patch

from src.main import webfetch, websearch


class TestWebSearch:
    """测试 websearch 函数"""

    def test_websearch_missing_api_key(self, monkeypatch):
        """测试缺少 API Key"""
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

    def test_websearch_invalid_limit(self, monkeypatch):
        """测试无效 limit 参数"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = websearch(query="test", limit=0)

        assert result["success"] is False
        assert result["error_code"] == "INVALID_LIMIT"

        result = websearch(query="test", limit=-5)

        assert result["success"] is False
        assert result["error_code"] == "INVALID_LIMIT"

    @patch('src.main.requests.get')
    def test_websearch_success(self, mock_get, monkeypatch):
        """测试成功搜索"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": [
                {
                    "title": "Jina AI - Your Search Foundation",
                    "url": "https://jina.ai/",
                    "description": "Best-in-class embeddings, rerankers",
                    "content": "",
                    "usage": {"tokens": 1429}
                },
                {
                    "title": "Jina AI GitHub",
                    "url": "https://github.com/jina-ai",
                    "description": "Open source neural search",
                    "content": "",
                    "usage": {"tokens": 850}
                }
            ],
            "meta": {
                "usage": {
                    "tokens": 2500
                }
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = websearch(query="Jina AI", limit=2)

        assert result["success"] is True
        assert result["result_count"] == 2
        assert result["total_tokens"] == 2500
        assert len(result["results"]) == 2
        assert result["results"][0]["title"] == "Jina AI - Your Search Foundation"
        assert result["results"][1]["url"] == "https://github.com/jina-ai"

    @patch('src.main.requests.get')
    def test_websearch_limit_results(self, mock_get, monkeypatch):
        """测试限制结果数量"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": [
                {"title": f"Result {i}", "url": f"https://example.com/{i}"}
                for i in range(10)
            ],
            "meta": {"usage": {"tokens": 5000}}
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = websearch(query="test", limit=3)

        assert result["success"] is True
        assert result["result_count"] == 3
        assert len(result["results"]) == 3

    @patch('src.main.requests.get')
    def test_websearch_api_error(self, mock_get, monkeypatch):
        """测试 API 返回错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 400,
            "status": 40000,
            "error": "Invalid request"
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = websearch(query="test")

        assert result["success"] is False
        assert result["error_code"] == "API_ERROR"

    @patch('src.main.requests.get')
    def test_websearch_timeout(self, mock_get, monkeypatch):
        """测试请求超时"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")
        mock_get.side_effect = Exception("Timeout")

        from requests.exceptions import Timeout
        mock_get.side_effect = Timeout()

        result = websearch(query="test")

        assert result["success"] is False
        assert result["error_code"] == "TIMEOUT"


class TestWebFetch:
    """测试 webfetch 函数"""

    def test_webfetch_missing_api_key(self, monkeypatch):
        """测试缺少 API Key"""
        monkeypatch.delenv("JINA_API_KEY", raising=False)

        result = webfetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "MISSING_API_KEY"

    def test_webfetch_invalid_url(self, monkeypatch):
        """测试无效 URL"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = webfetch(url="")

        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL"

    def test_webfetch_invalid_url_scheme(self, monkeypatch):
        """测试无效 URL 协议"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = webfetch(url="ftp://example.com")

        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL_SCHEME"

        result = webfetch(url="example.com")

        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL_SCHEME"

    @patch('src.main.requests.get')
    def test_webfetch_success(self, mock_get, monkeypatch):
        """测试成功抓取网页"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": {
                "title": "Example Domain",
                "description": "This is an example",
                "url": "https://www.example.com/",
                "content": "This domain is for use in documentation examples.",
                "publishedTime": "Thu, 09 Oct 2025 16:42:02 GMT",
                "metadata": {
                    "lang": "en",
                    "viewport": "width=device-width, initial-scale=1"
                },
                "warning": "This is a cached snapshot.",
                "usage": {
                    "tokens": 29
                }
            },
            "meta": {
                "usage": {
                    "tokens": 29
                }
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = webfetch(url="https://www.example.com")

        assert result["success"] is True
        assert result["title"] == "Example Domain"
        assert result["description"] == "This is an example"
        assert result["content"] == "This domain is for use in documentation examples."
        assert result["published_time"] == "Thu, 09 Oct 2025 16:42:02 GMT"
        assert result["metadata"]["lang"] == "en"
        assert result["tokens"] == 29

    @patch('src.main.requests.get')
    def test_webfetch_api_error(self, mock_get, monkeypatch):
        """测试 API 返回错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.json.return_value = {
            "code": 404,
            "status": 40400,
            "error": "Page not found"
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = webfetch(url="https://example.com/notfound")

        assert result["success"] is False
        assert result["error_code"] == "API_ERROR"

    @patch('src.main.requests.get')
    def test_webfetch_timeout(self, mock_get, monkeypatch):
        """测试请求超时"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        from requests.exceptions import Timeout
        mock_get.side_effect = Timeout()

        result = webfetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "TIMEOUT"

    @patch('src.main.requests.get')
    def test_webfetch_request_error(self, mock_get, monkeypatch):
        """测试网络请求错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        from requests.exceptions import RequestException
        mock_get.side_effect = RequestException("Connection failed")

        result = webfetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "REQUEST_ERROR"
