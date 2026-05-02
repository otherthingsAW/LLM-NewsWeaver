import pytest
from unittest.mock import Mock, patch
from bs4 import BeautifulSoup
from app.fetcher import ArticleFetcher
from app.fetcher.exceptions import (
    NetworkTimeoutException,
    DeadLinkException,
    AntiScrapingException,
    ParseException,
    RateLimitException
)


class TestArticleFetcher:
    @pytest.fixture
    def fetcher(self):
        return ArticleFetcher()
    
    @pytest.fixture
    def sample_html(self):
        return """<!DOCTYPE html>
<html>
<head>
    <title>Test Article - Example Site</title>
    <meta name="description" content="This is a test article description">
    <meta name="author" content="Test Author">
    <meta property="og:title" content="Test Article OpenGraph Title">
    <meta property="og:description" content="OpenGraph description">
</head>
<body>
    <article>
        <h1 class="post-title">Test Article Title</h1>
        <div class="byline">By Test Author</div>
        <div class="post-content">
            <p>This is the first paragraph of the article content.</p>
            <p>This is the second paragraph with more details.</p>
            <p>Here's a third paragraph for testing purposes.</p>
        </div>
        <div class="post-tags">
            <a href="/tag/tech">Technology</a>
            <a href="/tag/python">Python</a>
        </div>
    </article>
    <script>var someScript = 'should be removed';</script>
    <style>.someStyle { color: red; }</style>
</body>
</html>"""
    
    @pytest.fixture
    def cloudflare_html(self):
        return """<!DOCTYPE html>
<html>
<head>
    <title>Just a moment...</title>
</head>
<body>
    <div class="cf-browser-verification">
        <p>Checking your browser before accessing...</p>
    </div>
</body>
</html>"""
    
    def test_init_default_config(self):
        fetcher = ArticleFetcher()
        assert fetcher.timeout == 30
        assert fetcher.max_retries == 3
        assert fetcher.retry_delay == 5
        assert 'User-Agent' in fetcher.headers
    
    def test_detect_anti_scraping_cloudflare(self, fetcher, cloudflare_html):
        assert fetcher._detect_anti_scraping(cloudflare_html) is True
    
    def test_detect_anti_scraping_normal(self, fetcher, sample_html):
        assert fetcher._detect_anti_scraping(sample_html) is False
    
    def test_detect_anti_scraping_captcha(self, fetcher):
        html_with_captcha = '<html><body><div>Please solve the CAPTCHA</div></body></html>'
        assert fetcher._detect_anti_scraping(html_with_captcha) is True
    
    def test_extract_title_from_h1(self, fetcher, sample_html):
        soup = BeautifulSoup(sample_html, 'lxml')
        title = fetcher._extract_title(soup, 'Fallback Title')
        assert title == 'Test Article Title'
    
    def test_extract_title_from_meta(self, fetcher):
        html = """<html><head>
            <meta property="og:title" content="OG Title">
            <title>Page Title</title>
        </head></html>"""
        soup = BeautifulSoup(html, 'lxml')
        title = fetcher._extract_title(soup, '')
        assert title == 'OG Title'
    
    def test_extract_title_fallback(self, fetcher):
        html = '<html><head></head><body></body></html>'
        soup = BeautifulSoup(html, 'lxml')
        title = fetcher._extract_title(soup, 'Fallback Title')
        assert title == 'Fallback Title'
    
    def test_extract_author(self, fetcher, sample_html):
        soup = BeautifulSoup(sample_html, 'lxml')
        author = fetcher._extract_author(soup, '')
        assert 'Test Author' in author
    
    def test_extract_author_from_meta(self, fetcher):
        html = '<html><head><meta name="author" content="Meta Author"></head></html>'
        soup = BeautifulSoup(html, 'lxml')
        author = fetcher._extract_author(soup, '')
        assert author == 'Meta Author'
    
    def test_extract_main_content(self, fetcher, sample_html):
        soup = BeautifulSoup(sample_html, 'lxml')
        content = fetcher._extract_main_content(soup, '')
        
        assert 'first paragraph' in content
        assert 'second paragraph' in content
        assert 'third paragraph' in content
        assert 'someScript' not in content
        assert 'someStyle' not in content
    
    def test_extract_main_content_fallback(self, fetcher):
        html = '<html><body><p>Simple content</p></body></html>'
        soup = BeautifulSoup(html, 'lxml')
        fallback = 'This is the fallback content which is longer than 100 characters. ' * 2
        content = fetcher._extract_main_content(soup, fallback)
        assert content == fallback
    
    def test_extract_summary(self, fetcher, sample_html):
        soup = BeautifulSoup(sample_html, 'lxml')
        summary = fetcher._extract_summary(soup, '')
        assert summary == 'This is a test article description' or summary == 'OpenGraph description'
    
    def test_extract_tags(self, fetcher, sample_html):
        soup = BeautifulSoup(sample_html, 'lxml')
        tags = fetcher._extract_tags(soup)
        assert 'Technology' in tags
        assert 'Python' in tags
    
    def test_parse_article(self, fetcher, sample_html):
        entry_data = {
            'title': 'Original Title',
            'author': 'Original Author',
            'content': 'Original Content',
            'summary': 'Original Summary',
            'published_at': None,
            'tags': []
        }
        
        result = fetcher._parse_article(sample_html, 'http://test.com/article', entry_data)
        
        assert result['url'] == 'http://test.com/article'
        assert result['title'] == 'Test Article Title'
        assert 'Test Author' in result['author']
        assert 'first paragraph' in result['content']
        assert 'Technology' in result['tags']
        assert result['raw_html'] == sample_html
    
    @patch('requests.get')
    def test_fetch_article_success(self, mock_get, fetcher, sample_html):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = sample_html
        mock_response.headers = {'Content-Type': 'text/html; charset=utf-8'}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        entry_data = {
            'title': 'Test Article',
            'author': 'Test Author',
            'content': 'Original Content',
            'summary': 'Original Summary',
            'tags': []
        }
        
        result = fetcher.fetch_article('http://test.com/article', entry_data)
        
        assert result['title'] == 'Test Article Title'
        assert 'first paragraph' in result['content']
        mock_get.assert_called_once()
    
    @patch('requests.get')
    def test_fetch_article_timeout(self, mock_get, fetcher):
        import requests
        mock_get.side_effect = requests.exceptions.Timeout('Connection timed out')
        
        with pytest.raises(NetworkTimeoutException):
            fetcher.fetch_article('http://test.com/article')
    
    @patch('requests.get')
    def test_fetch_article_404(self, mock_get, fetcher):
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception('Not Found')
        mock_get.return_value = mock_response
        
        with pytest.raises(DeadLinkException) as exc_info:
            fetcher.fetch_article('http://test.com/article')
        
        assert exc_info.value.status_code == 404
    
    @patch('requests.get')
    def test_fetch_article_403(self, mock_get, fetcher):
        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.raise_for_status.side_effect = Exception('Forbidden')
        mock_get.return_value = mock_response
        
        with pytest.raises(AntiScrapingException):
            fetcher.fetch_article('http://test.com/article')
    
    @patch('requests.get')
    def test_fetch_article_429(self, mock_get, fetcher):
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {'Retry-After': '30'}
        mock_response.raise_for_status.side_effect = Exception('Too Many Requests')
        mock_get.return_value = mock_response
        
        with pytest.raises(RateLimitException) as exc_info:
            fetcher.fetch_article('http://test.com/article')
        
        assert exc_info.value.retry_after == 30
    
    @patch('requests.get')
    def test_fetch_article_anti_scraping_content(self, mock_get, fetcher, cloudflare_html):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = cloudflare_html
        mock_response.headers = {'Content-Type': 'text/html'}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        with pytest.raises(AntiScrapingException):
            fetcher.fetch_article('http://test.com/article')
    
    @patch('requests.get')
    def test_fetch_article_non_html_content(self, mock_get, fetcher):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '{"json": "data"}'
        mock_response.headers = {'Content-Type': 'application/json'}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        with pytest.raises(ParseException):
            fetcher.fetch_article('http://test.com/article.json')