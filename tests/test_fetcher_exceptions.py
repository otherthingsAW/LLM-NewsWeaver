import pytest
from app.fetcher.exceptions import (
    FetcherException,
    NetworkTimeoutException,
    DeadLinkException,
    AntiScrapingException,
    ParseException,
    RateLimitException
)


class TestFetcherExceptions:
    def test_base_exception(self):
        exc = FetcherException('Test error', 'http://test.com')
        assert 'Test error' in str(exc)
        assert exc.url == 'http://test.com'
        assert exc.original_error is None
    
    def test_base_exception_without_url(self):
        exc = FetcherException('Test error')
        assert 'Test error' in str(exc)
        assert exc.url is None
    
    def test_base_exception_with_original_error(self):
        original = ValueError('Original error')
        exc = FetcherException('Test error', 'http://test.com', original)
        assert exc.original_error == original
    
    def test_network_timeout_exception(self):
        exc = NetworkTimeoutException(url='http://test.com')
        assert 'Network timeout' in str(exc)
        assert exc.url == 'http://test.com'
        assert isinstance(exc, FetcherException)
    
    def test_network_timeout_custom_message(self):
        exc = NetworkTimeoutException('Custom timeout message')
        assert 'Custom timeout message' in str(exc)
    
    def test_dead_link_exception(self):
        exc = DeadLinkException(url='http://test.com', status_code=404)
        assert 'Dead link' in str(exc)
        assert exc.status_code == 404
        assert isinstance(exc, FetcherException)
    
    def test_dead_link_exception_without_status(self):
        exc = DeadLinkException(url='http://test.com')
        assert exc.status_code is None
    
    def test_anti_scraping_exception(self):
        exc = AntiScrapingException(url='http://test.com', status_code=403)
        assert 'Anti-scraping' in str(exc)
        assert exc.status_code == 403
        assert isinstance(exc, FetcherException)
    
    def test_parse_exception(self):
        exc = ParseException(url='http://test.com', content_type='HTML')
        assert 'Failed to parse' in str(exc)
        assert exc.content_type == 'HTML'
        assert isinstance(exc, FetcherException)
    
    def test_rate_limit_exception(self):
        exc = RateLimitException(url='http://test.com', retry_after=60)
        assert 'Rate limit' in str(exc)
        assert exc.retry_after == 60
        assert isinstance(exc, FetcherException)
    
    def test_rate_limit_exception_without_retry_after(self):
        exc = RateLimitException(url='http://test.com')
        assert exc.retry_after is None
    
    def test_exception_hierarchy(self):
        assert issubclass(NetworkTimeoutException, FetcherException)
        assert issubclass(DeadLinkException, FetcherException)
        assert issubclass(AntiScrapingException, FetcherException)
        assert issubclass(ParseException, FetcherException)
        assert issubclass(RateLimitException, FetcherException)