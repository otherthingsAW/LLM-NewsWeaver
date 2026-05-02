import requests
import time
from bs4 import BeautifulSoup
from typing import Dict, Optional
from app.config import Config
from app.fetcher.exceptions import (
    NetworkTimeoutException,
    DeadLinkException,
    AntiScrapingException,
    ParseException,
    RateLimitException
)


class ArticleFetcher:
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.timeout = self.config.REQUEST_TIMEOUT
        self.max_retries = self.config.MAX_RETRIES
        self.retry_delay = self.config.RETRY_DELAY
        self.user_agent = self.config.USER_AGENT
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive'
        }
    
    def fetch_article(self, url: str, entry_data: Dict = None) -> Dict:
        entry_data = entry_data or {}
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    allow_redirects=True,
                    stream=True
                )
                
                if response.status_code == 429:
                    retry_after = response.headers.get('Retry-After', 60)
                    if attempt < self.max_retries - 1:
                        wait_time = int(retry_after) if retry_after.isdigit() else self.retry_delay
                        time.sleep(wait_time)
                        continue
                    raise RateLimitException(
                        message=f'Rate limit exceeded, retry after {retry_after} seconds',
                        url=url,
                        status_code=429,
                        retry_after=int(retry_after) if retry_after.isdigit() else 60
                    )
                
                if response.status_code in [403, 401]:
                    raise AntiScrapingException(
                        message=f'Access forbidden (status {response.status_code})',
                        url=url,
                        status_code=response.status_code
                    )
                
                if response.status_code in [404, 410]:
                    raise DeadLinkException(
                        message=f'Article not found (status {response.status_code})',
                        url=url,
                        status_code=response.status_code
                    )
                
                if response.status_code >= 500:
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay)
                        continue
                    raise DeadLinkException(
                        message=f'Server error (status {response.status_code})',
                        url=url,
                        status_code=response.status_code
                    )
                
                response.raise_for_status()
                
                content_type = response.headers.get('Content-Type', '')
                if 'text/html' not in content_type and 'application/xhtml+xml' not in content_type:
                    raise ParseException(
                        message=f'Unexpected content type: {content_type}',
                        url=url,
                        content_type=content_type
                    )
                
                html_content = response.text
                
                if self._detect_anti_scraping(html_content):
                    raise AntiScrapingException(
                        message='Anti-scraping mechanism detected in content',
                        url=url,
                        status_code=response.status_code
                    )
                
                parsed_article = self._parse_article(html_content, url, entry_data)
                
                return parsed_article
                
            except requests.exceptions.Timeout as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise NetworkTimeoutException(
                    message=f'Network timeout after {self.timeout} seconds',
                    url=url,
                    original_error=e
                )
            except requests.exceptions.ConnectionError as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise DeadLinkException(
                    message='Failed to connect to the server',
                    url=url,
                    original_error=e
                )
            except requests.exceptions.RequestException as e:
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay)
                        continue
                    raise ParseException(
                        message=f'Request failed: {str(e)}',
                        url=url,
                        original_error=e
                    )
        
        raise DeadLinkException(
            message=f'Failed after {self.max_retries} attempts',
            url=url
        )
    
    def _detect_anti_scraping(self, html_content: str) -> bool:
        anti_scraping_keywords = [
            'captcha',
            'Captcha',
            'CAPTCHA',
            'distil networks',
            'Distil Networks',
            'cloudflare',
            'Cloudflare',
            'CLOUDFLARE',
            'access denied',
            'Access Denied',
            'ACCESS DENIED',
            'rate limit',
            'Rate Limit',
            'RATE LIMIT',
            'please verify',
            'Please Verify',
            'PLEASE VERIFY',
            'checking your browser',
            'Checking your browser',
            'CHECKING YOUR BROWSER',
            'robot',
            'Robot',
            'ROBOT'
        ]
        
        for keyword in anti_scraping_keywords:
            if keyword in html_content:
                return True
        
        return False
    
    def _parse_article(self, html_content: str, url: str, entry_data: Dict = None) -> Dict:
        entry_data = entry_data or {}
        soup = BeautifulSoup(html_content, 'lxml')
        
        title = self._extract_title(soup, entry_data.get('title', ''))
        author = self._extract_author(soup, entry_data.get('author', ''))
        published_at = entry_data.get('published_at')
        content = self._extract_main_content(soup, entry_data.get('content', ''))
        summary = entry_data.get('summary', '') or self._extract_summary(soup, content[:200])
        tags = entry_data.get('tags', []) or self._extract_tags(soup)
        
        return {
            'url': url,
            'title': title,
            'author': author,
            'published_at': published_at,
            'summary': summary,
            'content': content,
            'tags': tags,
            'raw_html': html_content,
            'extraction_metadata': {
                'title_extracted': bool(title) and title != entry_data.get('title', ''),
                'author_extracted': bool(author) and author != entry_data.get('author', ''),
                'content_extracted': bool(content) and len(content) > len(entry_data.get('content', '')),
                'parser': 'BeautifulSoup'
            }
        }
    
    def _extract_title(self, soup: BeautifulSoup, fallback: str = '') -> str:
        title_selectors = [
            'article h1',
            'article h1.title',
            '.post-title',
            '.entry-title',
            'h1.post-title',
            'h1.entry-title',
            '.article-title',
            'meta[property="og:title"]',
            'meta[name="twitter:title"]',
            'title'
        ]
        
        for selector in title_selectors:
            try:
                if selector.startswith('meta'):
                    meta_tag = soup.select_one(selector)
                    if meta_tag and meta_tag.get('content'):
                        return meta_tag.get('content').strip()
                else:
                    tag = soup.select_one(selector)
                    if tag and tag.get_text().strip():
                        return tag.get_text().strip()
            except Exception:
                continue
        
        return fallback
    
    def _extract_author(self, soup: BeautifulSoup, fallback: str = '') -> str:
        author_selectors = [
            '.author-name',
            '.byline a',
            '.entry-author',
            '.post-author',
            '.article-author',
            'meta[name="author"]',
            'meta[property="article:author"]',
            '.byline'
        ]
        
        for selector in author_selectors:
            try:
                if selector.startswith('meta'):
                    meta_tag = soup.select_one(selector)
                    if meta_tag and meta_tag.get('content'):
                        return meta_tag.get('content').strip()
                else:
                    tag = soup.select_one(selector)
                    if tag and tag.get_text().strip():
                        text = tag.get_text().strip()
                        text = text.replace('by', '').replace('By', '').strip()
                        return text
            except Exception:
                continue
        
        return fallback
    
    def _extract_main_content(self, soup: BeautifulSoup, fallback: str = '') -> str:
        content_selectors = [
            'article',
            '.article-content',
            '.entry-content',
            '.post-content',
            '.article-body',
            '.post-body',
            '.content',
            '#content',
            '.main-content',
            '#main-content'
        ]
        
        unwanted_selectors = 'script, style, nav, footer, header, aside, .sidebar, .comments, .comment-section'
        
        for selector in content_selectors:
            try:
                tag = soup.select_one(selector)
                if tag:
                    for unwanted in tag.select(unwanted_selectors):
                        unwanted.decompose()
                    
                    text = tag.get_text(separator='\n', strip=True)
                    if text and len(text) > len(fallback):
                        return text
            except Exception:
                continue
        
        return fallback
    
    def _extract_summary(self, soup: BeautifulSoup, fallback: str = '') -> str:
        summary_selectors = [
            'meta[property="og:description"]',
            'meta[name="description"]',
            'meta[name="twitter:description"]',
            '.excerpt',
            '.post-excerpt',
            '.entry-excerpt'
        ]
        
        for selector in summary_selectors:
            try:
                if selector.startswith('meta'):
                    meta_tag = soup.select_one(selector)
                    if meta_tag and meta_tag.get('content'):
                        return meta_tag.get('content').strip()
                else:
                    tag = soup.select_one(selector)
                    if tag and tag.get_text().strip():
                        return tag.get_text().strip()
            except Exception:
                continue
        
        return fallback
    
    def _extract_tags(self, soup: BeautifulSoup) -> list:
        tags = []
        
        tag_selectors = [
            '.post-tags a',
            '.tags a',
            '.article-tags a',
            '.entry-tags a',
            'meta[property="article:tag"]'
        ]
        
        for selector in tag_selectors:
            try:
                if selector.startswith('meta'):
                    meta_tags = soup.select(selector)
                    for meta_tag in meta_tags:
                        if meta_tag.get('content'):
                            tag = meta_tag.get('content').strip()
                            if tag and tag not in tags:
                                tags.append(tag)
                else:
                    tag_elements = soup.select(selector)
                    for tag_element in tag_elements:
                        tag = tag_element.get_text().strip()
                        if tag and tag not in tags:
                            tags.append(tag)
            except Exception:
                continue
        
        return tags