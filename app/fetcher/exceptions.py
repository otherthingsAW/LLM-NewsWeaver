class FetcherException(Exception):
    def __init__(self, message: str, url: str = None, original_error: Exception = None):
        self.message = message
        self.url = url
        self.original_error = original_error
        super().__init__(self.message)
    
    def __str__(self):
        if self.url:
            return f'{self.message} (URL: {self.url})'
        return self.message


class NetworkTimeoutException(FetcherException):
    def __init__(self, message: str = 'Network timeout occurred', url: str = None, original_error: Exception = None):
        super().__init__(message, url, original_error)


class DeadLinkException(FetcherException):
    def __init__(self, message: str = 'Dead link encountered', url: str = None, original_error: Exception = None, status_code: int = None):
        self.status_code = status_code
        super().__init__(message, url, original_error)


class AntiScrapingException(FetcherException):
    def __init__(self, message: str = 'Anti-scraping protection detected', url: str = None, original_error: Exception = None, status_code: int = None):
        self.status_code = status_code
        super().__init__(message, url, original_error)


class ParseException(FetcherException):
    def __init__(self, message: str = 'Failed to parse content', url: str = None, original_error: Exception = None, content_type: str = None):
        self.content_type = content_type
        super().__init__(message, url, original_error)


class RateLimitException(FetcherException):
    def __init__(self, message: str = 'Rate limit exceeded', url: str = None, original_error: Exception = None, status_code: int = None, retry_after: int = None):
        self.status_code = status_code
        self.retry_after = retry_after
        super().__init__(message, url, original_error)