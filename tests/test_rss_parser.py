import pytest
from unittest.mock import Mock, patch
from datetime import datetime
import feedparser
from app.fetcher import RSSParser
from app.fetcher.exceptions import (
    NetworkTimeoutException,
    DeadLinkException,
    AntiScrapingException,
    ParseException,
    RateLimitException
)


class TestRSSParser:
    @pytest.fixture
    def parser(self):
        return RSSParser()
    
    @pytest.fixture
    def sample_rss_feed(self):
        return """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
    <channel>
        <title>Test Feed</title>
        <link>http://test.com</link>
        <description>Test RSS Feed</description>
        <item>
            <title>Test Article 1</title>
            <link>http://test.com/article1</link>
            <description>Test description 1</description>
            <pubDate>Mon, 01 May 2026 12:00:00 GMT</pubDate>
            <guid>http://test.com/article1</guid>
            <author>Test Author</author>
            <category>Technology</category>
            <category>Python</category>
        </item>
        <item>
            <title>Test Article 2</title>
            <link>http://test.com/article2</link>
            <description>Test description 2</description>
            <pubDate>Sun, 30 Apr 2026 12:00:00 GMT</pubDate>
            <guid>http://test.com/article2</guid>
        </item>
    </channel>
</rss>"""
    
    def test_init_default_config(self):
        parser = RSSParser()
        assert parser.timeout == 30
        assert parser.max_retries == 3
        assert 'User-Agent' in parser.headers
    
    def test_parse_feed(self, parser, sample_rss_feed):
        feed = feedparser.parse(sample_rss_feed)
        result = parser.parse_feed(feed, feed_id=1)
        
        assert result['title'] == 'Test Feed'
        assert result['link'] == 'http://test.com'
        assert len(result['entries']) == 2
        
        entry1 = result['entries'][0]
        assert entry1['title'] == 'Test Article 1'
        assert entry1['link'] == 'http://test.com/article1'
        assert entry1['author'] == 'Test Author'
        assert 'Technology' in entry1['tags']
        assert 'Python' in entry1['tags']
        assert entry1['feed_id'] == 1
    
    def test_parse_entry(self, parser):
        entry_data = {
            'title': 'Test Article',
            'link': 'http://test.com/article',
            'summary': 'Test summary',
            'description': 'Test description',
            'id': 'test-guid-123',
            'author': 'John Doe',
            'authors': [{'name': 'Jane Doe'}],
            'tags': [{'term': 'Tech'}, {'term': 'News'}],
            'published_parsed': (2026, 5, 1, 12, 0, 0, 0, 121, -1),
            'updated_parsed': (2026, 5, 2, 10, 0, 0, 1, 122, -1)
        }
        
        entry = feedparser.FeedParserDict(entry_data)
        result = parser._parse_entry(entry, feed_id=1)
        
        assert result is not None
        assert result['title'] == 'Test Article'
        assert result['link'] == 'http://test.com/article'
        assert result['guid'] == 'test-guid-123'
        assert result['feed_id'] == 1
        assert 'Tech' in result['tags']
        assert 'News' in result['tags']
        assert result['published_at'] is not None
    
    def test_parse_entry_missing_link(self, parser):
        entry_data = {
            'title': 'Test Article',
            'summary': 'Test summary'
        }
        entry = feedparser.FeedParserDict(entry_data)
        result = parser._parse_entry(entry)
        assert result is None
    
    def test_parse_datetime(self, parser):
        time_struct = (2026, 5, 1, 12, 0, 0, 0, 121, -1)
        result = parser._parse_datetime(time_struct)
        assert result is not None
        assert result.year == 2026
        assert result.month == 5
        assert result.day == 1
    
    def test_parse_datetime_none(self, parser):
        result = parser._parse_datetime(None)
        assert result is None
    
    def test_get_latest_entries(self, parser, sample_rss_feed):
        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.content = sample_rss_feed.encode('utf-8')
            mock_response.raise_for_status.return_value = None
            mock_response.headers = {'Content-Type': 'application/rss+xml'}
            mock_get.return_value = mock_response
            
            entries = parser.get_latest_entries('http://test.com/rss', feed_id=1, limit=1)
            
            assert len(entries) == 1
            assert entries[0]['title'] == 'Test Article 1'
            assert entries[0]['feed_id'] == 1
    
    @patch('requests.get')
    def test_fetch_feed_timeout(self, mock_get, parser):
        import requests
        mock_get.side_effect = requests.exceptions.Timeout('Connection timed out')
        
        with pytest.raises(NetworkTimeoutException) as exc_info:
            parser.fetch_feed('http://test.com/rss')
        
        assert 'timeout' in str(exc_info.value).lower()
        assert exc_info.value.url == 'http://test.com/rss'
    
    @patch('requests.get')
    def test_fetch_feed_404(self, mock_get, parser):
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception('Not Found')
        mock_get.return_value = mock_response
        
        with pytest.raises(DeadLinkException) as exc_info:
            parser.fetch_feed('http://test.com/rss')
        
        assert exc_info.value.status_code == 404
    
    @patch('requests.get')
    def test_fetch_feed_403(self, mock_get, parser):
        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.raise_for_status.side_effect = Exception('Forbidden')
        mock_get.return_value = mock_response
        
        with pytest.raises(AntiScrapingException) as exc_info:
            parser.fetch_feed('http://test.com/rss')
        
        assert exc_info.value.status_code == 403
    
    @patch('requests.get')
    def test_fetch_feed_429(self, mock_get, parser):
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {'Retry-After': '60'}
        mock_response.raise_for_status.side_effect = Exception('Too Many Requests')
        mock_get.return_value = mock_response
        
        with pytest.raises(RateLimitException) as exc_info:
            parser.fetch_feed('http://test.com/rss')
        
        assert exc_info.value.retry_after == 60
    
    @patch('requests.get')
    def test_fetch_feed_connection_error(self, mock_get, parser):
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError('Connection refused')
        
        with pytest.raises(DeadLinkException):
            parser.fetch_feed('http://test.com/rss')
    
    def test_fetch_and_parse(self, parser, sample_rss_feed):
        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.content = sample_rss_feed.encode('utf-8')
            mock_response.raise_for_status.return_value = None
            mock_response.headers = {'Content-Type': 'application/rss+xml'}
            mock_get.return_value = mock_response
            
            result = parser.fetch_and_parse('http://test.com/rss', feed_id=1)
            
            assert result['title'] == 'Test Feed'
            assert len(result['entries']) == 2