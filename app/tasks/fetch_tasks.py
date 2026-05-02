import logging
from datetime import datetime
from typing import Dict, List, Optional, Any

from app.celery_app import celery
from app.models import db, RSSFeed, Article
from app.fetcher import (
    RSSParser,
    ArticleFetcher,
    FetcherException,
    NetworkTimeoutException,
    DeadLinkException,
    AntiScrapingException,
    ParseException,
    RateLimitException
)
from app.queue import get_message_queue

logger = logging.getLogger(__name__)


@celery.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_rss_feed(self, feed_id: int) -> Dict[str, Any]:
    """
    Celery task to fetch and parse an RSS feed.
    
    Args:
        feed_id: The ID of the RSSFeed to fetch
        
    Returns:
        A dictionary containing the result of the fetch operation
    """
    try:
        feed = RSSFeed.query.get(feed_id)
        
        if not feed:
            logger.error(f'RSS feed with ID {feed_id} not found')
            return {
                'success': False,
                'feed_id': feed_id,
                'error': 'Feed not found'
            }
        
        if not feed.is_active:
            logger.info(f'RSS feed {feed_id} is inactive, skipping')
            return {
                'success': True,
                'feed_id': feed_id,
                'skipped': True,
                'reason': 'Feed is inactive'
            }
        
        logger.info(f'Fetching RSS feed: {feed.name} ({feed.url})')
        
        parser = RSSParser()
        
        try:
            entries = parser.get_latest_entries(feed.url, feed_id=feed_id)
            
            feed.last_fetched_at = datetime.utcnow()
            feed.fetch_status = 'success'
            db.session.commit()
            
            new_entries = []
            for entry in entries:
                if not Article.guid_exists(entry['guid']):
                    new_entries.append(entry)
            
            logger.info(f'Found {len(entries)} entries, {len(new_entries)} new for feed {feed_id}')
            
            if new_entries:
                process_feed_entries.delay(feed_id, new_entries)
            
            return {
                'success': True,
                'feed_id': feed_id,
                'total_entries': len(entries),
                'new_entries': len(new_entries),
                'feed_url': feed.url
            }
            
        except NetworkTimeoutException as e:
            logger.warning(f'Network timeout fetching feed {feed_id}: {e}')
            feed.fetch_status = 'timeout'
            db.session.commit()
            
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))
            
            return {
                'success': False,
                'feed_id': feed_id,
                'error': 'Network timeout',
                'error_type': 'timeout'
            }
            
        except DeadLinkException as e:
            logger.error(f'Dead link for feed {feed_id}: {e}')
            feed.fetch_status = 'dead_link'
            db.session.commit()
            
            return {
                'success': False,
                'feed_id': feed_id,
                'error': str(e),
                'error_type': 'dead_link',
                'status_code': e.status_code
            }
            
        except AntiScrapingException as e:
            logger.warning(f'Anti-scraping detected for feed {feed_id}: {e}')
            feed.fetch_status = 'blocked'
            db.session.commit()
            
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=300)
            
            return {
                'success': False,
                'feed_id': feed_id,
                'error': str(e),
                'error_type': 'anti_scraping',
                'status_code': e.status_code
            }
            
        except RateLimitException as e:
            logger.warning(f'Rate limit exceeded for feed {feed_id}: {e}')
            feed.fetch_status = 'rate_limited'
            db.session.commit()
            
            retry_delay = e.retry_after or 60
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=retry_delay)
            
            return {
                'success': False,
                'feed_id': feed_id,
                'error': str(e),
                'error_type': 'rate_limit',
                'retry_after': e.retry_after
            }
            
        except ParseException as e:
            logger.error(f'Parse error for feed {feed_id}: {e}')
            feed.fetch_status = 'parse_error'
            db.session.commit()
            
            return {
                'success': False,
                'feed_id': feed_id,
                'error': str(e),
                'error_type': 'parse_error'
            }
            
        except Exception as e:
            logger.error(f'Unexpected error fetching feed {feed_id}: {e}', exc_info=True)
            feed.fetch_status = 'error'
            db.session.commit()
            
            return {
                'success': False,
                'feed_id': feed_id,
                'error': str(e),
                'error_type': 'unknown'
            }
            
    except Exception as e:
        logger.error(f'Error in fetch_rss_feed task: {e}', exc_info=True)
        return {
            'success': False,
            'feed_id': feed_id,
            'error': str(e),
            'error_type': 'task_error'
        }


@celery.task(bind=True, max_retries=2, default_retry_delay=30)
def process_feed_entries(self, feed_id: int, entries: List[Dict]) -> Dict[str, Any]:
    """
    Celery task to process feed entries: save to database and queue for content fetching.
    
    Args:
        feed_id: The ID of the RSSFeed
        entries: List of entry dictionaries from RSS parsing
        
    Returns:
        A dictionary containing processing results
    """
    try:
        saved_count = 0
        queued_count = 0
        
        for entry in entries:
            try:
                if Article.guid_exists(entry['guid']):
                    continue
                
                article = Article(
                    feed_id=feed_id,
                    guid=entry['guid'],
                    title=entry['title'][:500] if entry['title'] else 'Untitled',
                    url=entry['link'][:1000] if entry['link'] else '',
                    author=entry.get('author', '')[:200] if entry.get('author') else None,
                    summary=entry.get('summary', ''),
                    content=entry.get('content', ''),
                    published_at=entry.get('published_at'),
                    tags=entry.get('tags', []),
                    status='fetched',
                    processing_status='pending'
                )
                
                db.session.add(article)
                db.session.commit()
                saved_count += 1
                
                fetch_article_content.delay(article.id)
                queued_count += 1
                
                logger.info(f'Saved and queued article: {article.title} (ID: {article.id})')
                
            except Exception as e:
                logger.error(f'Error processing entry: {e}', exc_info=True)
                db.session.rollback()
                continue
        
        return {
            'success': True,
            'feed_id': feed_id,
            'saved_count': saved_count,
            'queued_count': queued_count,
            'total_entries': len(entries)
        }
        
    except Exception as e:
        logger.error(f'Error in process_feed_entries task: {e}', exc_info=True)
        return {
            'success': False,
            'feed_id': feed_id,
            'error': str(e)
        }


@celery.task(bind=True, max_retries=2, default_retry_delay=60)
def fetch_article_content(self, article_id: int) -> Dict[str, Any]:
    """
    Celery task to fetch the full content of an article.
    
    Args:
        article_id: The ID of the Article to fetch
        
    Returns:
        A dictionary containing the fetch result
    """
    try:
        article = Article.query.get(article_id)
        
        if not article:
            logger.error(f'Article with ID {article_id} not found')
            return {
                'success': False,
                'article_id': article_id,
                'error': 'Article not found'
            }
        
        if not article.url:
            logger.warning(f'Article {article_id} has no URL')
            article.status = 'failed'
            article.processing_status = 'error'
            db.session.commit()
            return {
                'success': False,
                'article_id': article_id,
                'error': 'No URL provided'
            }
        
        logger.info(f'Fetching article content: {article.title} ({article.url})')
        
        fetcher = ArticleFetcher()
        
        entry_data = {
            'title': article.title,
            'author': article.author,
            'content': article.content,
            'summary': article.summary,
            'published_at': article.published_at,
            'tags': article.tags
        }
        
        try:
            fetched_data = fetcher.fetch_article(article.url, entry_data)
            
            article.content = fetched_data.get('content', article.content)
            article.raw_html = fetched_data.get('raw_html')
            article.author = fetched_data.get('author', article.author) or article.author
            article.tags = fetched_data.get('tags', article.tags) or article.tags
            article.status = 'fetched'
            article.processing_status = 'ready'
            article.extra_metadata = fetched_data.get('extraction_metadata', {})
            
            db.session.commit()
            
            message_queue = get_message_queue()
            article_dict = article.to_dict(include_content=True)
            message_queue.publish_article(article_dict, 'article.fetched')
            
            logger.info(f'Successfully fetched article {article_id} and published to queue')
            
            return {
                'success': True,
                'article_id': article_id,
                'url': article.url,
                'content_length': len(article.content) if article.content else 0,
                'published_to_queue': True
            }
            
        except NetworkTimeoutException as e:
            logger.warning(f'Network timeout fetching article {article_id}: {e}')
            article.status = 'failed'
            article.processing_status = 'timeout'
            db.session.commit()
            
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=30 * (self.request.retries + 1))
            
            return {
                'success': False,
                'article_id': article_id,
                'error': str(e),
                'error_type': 'timeout'
            }
            
        except DeadLinkException as e:
            logger.error(f'Dead link for article {article_id}: {e}')
            article.status = 'failed'
            article.processing_status = 'dead_link'
            db.session.commit()
            
            return {
                'success': False,
                'article_id': article_id,
                'error': str(e),
                'error_type': 'dead_link'
            }
            
        except AntiScrapingException as e:
            logger.warning(f'Anti-scraping detected for article {article_id}: {e}')
            article.status = 'failed'
            article.processing_status = 'blocked'
            db.session.commit()
            
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=120)
            
            return {
                'success': False,
                'article_id': article_id,
                'error': str(e),
                'error_type': 'anti_scraping'
            }
            
        except ParseException as e:
            logger.error(f'Parse error for article {article_id}: {e}')
            article.status = 'failed'
            article.processing_status = 'parse_error'
            db.session.commit()
            
            return {
                'success': False,
                'article_id': article_id,
                'error': str(e),
                'error_type': 'parse_error'
            }
            
        except Exception as e:
            logger.error(f'Unexpected error fetching article {article_id}: {e}', exc_info=True)
            article.status = 'failed'
            article.processing_status = 'error'
            db.session.commit()
            
            return {
                'success': False,
                'article_id': article_id,
                'error': str(e),
                'error_type': 'unknown'
            }
            
    except Exception as e:
        logger.error(f'Error in fetch_article_content task: {e}', exc_info=True)
        return {
            'success': False,
            'article_id': article_id,
            'error': str(e),
            'error_type': 'task_error'
        }


@celery.task
def schedule_all_feeds() -> Dict[str, Any]:
    """
    Celery task to schedule fetching for all active RSS feeds.
    
    This task is intended to be run periodically by Celery Beat.
    
    Returns:
        A dictionary containing scheduling results
    """
    try:
        active_feeds = RSSFeed.query.filter_by(is_active=True).all()
        
        scheduled_count = 0
        for feed in active_feeds:
            fetch_rss_feed.delay(feed.id)
            scheduled_count += 1
            logger.info(f'Scheduled fetch for feed: {feed.name} (ID: {feed.id})')
        
        return {
            'success': True,
            'scheduled_count': scheduled_count,
            'total_active_feeds': len(active_feeds)
        }
        
    except Exception as e:
        logger.error(f'Error in schedule_all_feeds task: {e}', exc_info=True)
        return {
            'success': False,
            'error': str(e)
        }