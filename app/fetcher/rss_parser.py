import feedparser
import requests
from datetime import datetime
from typing import List, Dict, Optional
from app.config import Config
from app.fetcher.exceptions import (
    NetworkTimeoutException,
    DeadLinkException,
    AntiScrapingException,
    ParseException,
    RateLimitException
)


class RSSParser:
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.timeout = self.config.REQUEST_TIMEOUT
        self.max_retries = self.config.MAX_RETRIES
        self.user_agent = self.config.USER_AGENT
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'application/rss+xml, application/atom+xml, application/xml;q=0.9, text/xml;q=0.8, */*;q=0.7'
        }
    
    def fetch_feed(self, url: str) -> feedparser.FeedParserDict:
        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    allow_redirects=True
                )
                
                if response.status_code == 429:
                    retry_after = response.headers.get('Retry-After', 60)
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
                        message=f'Feed not found (status {response.status_code})',
                        url=url,
                        status_code=response.status_code
                    )
                
                if response.status_code >= 500:
                    if attempt < self.max_retries - 1:
                        continue
                    raise DeadLinkException(
                        message=f'Server error (status {response.status_code})',
                        url=url,
                        status_code=response.status_code
                    )
                
                response.raise_for_status()
                
                feed = feedparser.parse(response.content)
                
                if feed.bozo != 0 and feed.entries:
                    pass
                elif feed.bozo != 0 and not feed.entries:
                    raise ParseException(
                        message=f'Failed to parse feed: {feed.bozo_exception}',
                        url=url,
                        content_type='RSS/Atom'
                    )
                
                return feed
                
            except requests.exceptions.Timeout as e:
                if attempt < self.max_retries - 1:
                    continue
                raise NetworkTimeoutException(
                    message=f'Network timeout after {self.timeout} seconds',
                    url=url,
                    original_error=e
                )
            except requests.exceptions.ConnectionError as e:
                if attempt < self.max_retries - 1:
                    continue
                raise DeadLinkException(
                    message='Failed to connect to the server',
                    url=url,
                    original_error=e
                )
            except requests.exceptions.RequestException as e:
                if attempt < self.max_retries - 1:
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
    
    def parse_feed(self, feed: feedparser.FeedParserDict, feed_id: int = None) -> Dict:
        feed_info = {
            'title': feed.feed.get('title', ''),
            'subtitle': feed.feed.get('subtitle', ''),
            'link': feed.feed.get('link', ''),
            'updated': self._parse_datetime(feed.feed.get('updated_parsed') or feed.feed.get('published_parsed')),
            'entries': []
        }
        
        for entry in feed.entries:
            entry_data = self._parse_entry(entry, feed_id)
            if entry_data:
                feed_info['entries'].append(entry_data)
        
        return feed_info
    
    def _parse_entry(self, entry: feedparser.FeedParserDict, feed_id: int = None) -> Optional[Dict]:
        try:
            link = entry.get('link', '')
            if not link:
                return None
            
            title = entry.get('title', 'Untitled')
            summary = entry.get('summary', '') or entry.get('description', '')
            
            if 'content' in entry and entry.content:
                content = entry.content[0].get('value', '') if entry.content else ''
            else:
                content = summary
            
            published = self._parse_datetime(
                entry.get('published_parsed') or 
                entry.get('updated_parsed') or 
                entry.get('created_parsed')
            )
            
            guid = entry.get('id', '') or link
            
            author = entry.get('author', '')
            if 'authors' in entry and entry.authors:
                author = entry.authors[0].get('name', author)
            
            tags = []
            if 'tags' in entry and entry.tags:
                tags = [tag.get('term', '') for tag in entry.tags if tag.get('term')]
            
            return {
                'feed_id': feed_id,
                'guid': guid,
                'title': title,
                'link': link,
                'summary': summary,
                'content': content,
                'published_at': published,
                'author': author,
                'tags': tags,
                'raw_entry': {
                    'title': title,
                    'link': link,
                    'summary': summary,
                    'content': content,
                    'published': str(published) if published else None,
                    'author': author,
                    'tags': tags
                }
            }
        except Exception:
            return None
    
    def _parse_datetime(self, time_struct) -> Optional[datetime]:
        if time_struct is None:
            return None
        try:
            return datetime(*time_struct[:6])
        except (TypeError, ValueError):
            return None
    
    def fetch_and_parse(self, url: str, feed_id: int = None) -> Dict:
        feed = self.fetch_feed(url)
        return self.parse_feed(feed, feed_id)
    
    def get_latest_entries(self, url: str, feed_id: int = None, limit: int = None) -> List[Dict]:
        feed_info = self.fetch_and_parse(url, feed_id)
        entries = feed_info.get('entries', [])
        
        if limit:
            entries = entries[:limit]
        
        return entries