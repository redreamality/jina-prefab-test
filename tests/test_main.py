"""
预制件核心函数测试

测试 Jina AI Web Search & Fetch 预制件的所有函数。
"""

from unittest.mock import Mock, patch

from src.main import web_fetch, web_search


class TestWebSearch:
    """测试网络搜索功能"""

    def test_web_search_missing_api_key(self, monkeypatch):
        """测试缺少 API Key"""
        monkeypatch.delenv("JINA_API_KEY", raising=False)

        result = web_search(query="Jina AI")

        assert result["success"] is False
        assert result["error_code"] == "MISSING_API_KEY"

    def test_web_search_invalid_query(self, monkeypatch):
        """测试无效查询"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = web_search(query="")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_QUERY"

        result = web_search(query="   ")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_QUERY"

    def test_web_search_invalid_top_k(self, monkeypatch):
        """测试无效 top_k 参数"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = web_search(query="test", top_k=0)
        assert result["success"] is False
        assert result["error_code"] == "INVALID_TOP_K"

        result = web_search(query="test", top_k=21)
        assert result["success"] is False
        assert result["error_code"] == "INVALID_TOP_K"

    @patch('src.main.requests.get')
    def test_web_search_success(self, mock_get, monkeypatch):
        """测试成功的搜索请求"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": [
                {
                    "title": "Jina AI - Your Search Foundation",
                    "url": "https://jina.ai/",
                    "description": "Best-in-class embeddings, rerankers",
                    "content": "Search AI for multilingual data"
                },
                {
                    "title": "Jina AI Documentation",
                    "url": "https://docs.jina.ai/",
                    "description": "Official documentation",
                    "content": "Learn how to use Jina AI"
                }
            ],
            "meta": {
                "usage": {
                    "tokens": 1429
                }
            }
        }
        mock_get.return_value = mock_response

        result = web_search(query="Jina AI", top_k=2)

        assert result["success"] is True
        assert result["total_results"] == 2
        assert result["tokens_used"] == 1429
        assert len(result["results"]) == 2
        assert result["results"][0]["title"] == "Jina AI - Your Search Foundation"
        assert result["results"][0]["url"] == "https://jina.ai/"

    @patch('src.main.requests.get')
    def test_web_search_invalid_api_key(self, mock_get, monkeypatch):
        """测试无效 API Key"""
        monkeypatch.setenv("JINA_API_KEY", "invalid-key")

        mock_response = Mock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response

        result = web_search(query="test")

        assert result["success"] is False
        assert result["error_code"] == "INVALID_API_KEY"

    @patch('src.main.requests.get')
    def test_web_search_api_error(self, mock_get, monkeypatch):
        """测试 API 返回错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "code": 500,
            "status": 50000,
            "data": []
        }
        mock_get.return_value = mock_response

        result = web_search(query="test")

        assert result["success"] is False
        assert result["error_code"] == "API_ERROR"

    @patch('src.main.requests.get')
    def test_web_search_timeout(self, mock_get, monkeypatch):
        """测试请求超时"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        import requests
        mock_get.side_effect = requests.exceptions.Timeout()

        result = web_search(query="test")

        assert result["success"] is False
        assert result["error_code"] == "TIMEOUT"

    @patch('src.main.requests.get')
    def test_web_search_network_error(self, mock_get, monkeypatch):
        """测试网络错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError("Network error")

        result = web_search(query="test")

        assert result["success"] is False
        assert result["error_code"] == "NETWORK_ERROR"


class TestWebFetch:
    """测试网页获取功能"""

    def test_web_fetch_missing_api_key(self, monkeypatch):
        """测试缺少 API Key"""
        monkeypatch.delenv("JINA_API_KEY", raising=False)

        result = web_fetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "MISSING_API_KEY"

    def test_web_fetch_invalid_url(self, monkeypatch):
        """测试无效 URL"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = web_fetch(url="")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL"

        result = web_fetch(url="   ")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL"

    def test_web_fetch_invalid_url_scheme(self, monkeypatch):
        """测试无效 URL 协议"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        result = web_fetch(url="ftp://example.com")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL_SCHEME"

        result = web_fetch(url="example.com")
        assert result["success"] is False
        assert result["error_code"] == "INVALID_URL_SCHEME"

    @patch('src.main.requests.get')
    def test_web_fetch_success(self, mock_get, monkeypatch):
        """测试成功的网页获取请求"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "code": 200,
            "status": 20000,
            "data": {
                "title": "Example Domain",
                "description": "Example website",
                "url": "https://www.example.com/",
                "content": "This domain is for use in documentation examples.",
                "publishedTime": "Thu, 09 Oct 2025 16:42:02 GMT",
                "metadata": {
                    "lang": "en",
                    "viewport": "width=device-width, initial-scale=1"
                },
                "warning": "",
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
        mock_get.return_value = mock_response

        result = web_fetch(url="https://www.example.com")

        assert result["success"] is True
        assert result["title"] == "Example Domain"
        assert result["url"] == "https://www.example.com/"
        assert result["content"] == "This domain is for use in documentation examples."
        assert result["tokens_used"] == 29
        assert result["metadata"]["lang"] == "en"

    @patch('src.main.requests.get')
    def test_web_fetch_invalid_api_key(self, mock_get, monkeypatch):
        """测试无效 API Key"""
        monkeypatch.setenv("JINA_API_KEY", "invalid-key")

        mock_response = Mock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response

        result = web_fetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "INVALID_API_KEY"

    @patch('src.main.requests.get')
    def test_web_fetch_api_error(self, mock_get, monkeypatch):
        """测试 API 返回错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "code": 500,
            "status": 50000,
            "data": {}
        }
        mock_get.return_value = mock_response

        result = web_fetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "API_ERROR"

    @patch('src.main.requests.get')
    def test_web_fetch_timeout(self, mock_get, monkeypatch):
        """测试请求超时"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        import requests
        mock_get.side_effect = requests.exceptions.Timeout()

        result = web_fetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "TIMEOUT"

    @patch('src.main.requests.get')
    def test_web_fetch_network_error(self, mock_get, monkeypatch):
        """测试网络错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError("Network error")

        result = web_fetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "NETWORK_ERROR"

    @patch('src.main.requests.get')
    def test_web_fetch_unexpected_error(self, mock_get, monkeypatch):
        """测试意外错误"""
        monkeypatch.setenv("JINA_API_KEY", "test-api-key")

        mock_get.side_effect = Exception("Unexpected error")

        result = web_fetch(url="https://example.com")

        assert result["success"] is False
        assert result["error_code"] == "UNEXPECTED_ERROR"
