import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, Optional
from app.config import Config

logger = logging.getLogger(__name__)


class MessageQueue(ABC):
    @abstractmethod
    def publish(self, queue_name: str, message: Dict[str, Any]) -> bool:
        pass
    
    @abstractmethod
    def publish_article(self, article_data: Dict[str, Any], event_type: str = 'article.fetched') -> bool:
        pass
    
    @abstractmethod
    def close(self) -> None:
        pass


class RedisMessageQueue(MessageQueue):
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self._redis = None
        self._connected = False
    
    def _get_redis(self):
        if self._redis is None:
            try:
                import redis
                broker_url = self.config.CELERY_BROKER_URL
                self._redis = redis.from_url(broker_url, decode_responses=False)
                self._connected = True
                logger.info('Connected to Redis message queue')
            except ImportError:
                logger.warning('Redis not installed, falling back to mock queue')
                self._connected = False
            except Exception as e:
                logger.error(f'Failed to connect to Redis: {e}')
                self._connected = False
        return self._redis
    
    def publish(self, queue_name: str, message: Dict[str, Any]) -> bool:
        redis = self._get_redis()
        
        if redis is None:
            logger.warning(f'Not connected to Redis, dropping message: {queue_name}')
            return False
        
        if self._redis is None:
            self._redis = redis
        
        try:
            message_body = json.dumps(message, ensure_ascii=False, default=self._json_default)
            redis.lpush(queue_name, message_body)
            logger.debug(f'Published message to queue: {queue_name}')
            return True
        except Exception as e:
            logger.error(f'Failed to publish message to {queue_name}: {e}')
            return False
    
    def publish_article(self, article_data: Dict[str, Any], event_type: str = 'article.fetched') -> bool:
        message = {
            'event_type': event_type,
            'timestamp': datetime.utcnow().isoformat(),
            'article': article_data,
            'metadata': {
                'source': 'fetcher',
                'version': '1.0'
            }
        }
        
        queue_name = f'articles:{event_type.split(".")[-1]}'
        
        return self.publish(queue_name, message)
    
    def _json_default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f'Object of type {obj.__class__.__name__} is not JSON serializable')
    
    def close(self) -> None:
        if self._redis is not None:
            try:
                self._redis.close()
            except Exception:
                pass
            self._redis = None
            self._connected = False


class MockMessageQueue(MessageQueue):
    def __init__(self):
        self.messages = {}
        logger.info('Initialized MockMessageQueue for testing')
    
    def publish(self, queue_name: str, message: Dict[str, Any]) -> bool:
        if queue_name not in self.messages:
            self.messages[queue_name] = []
        
        self.messages[queue_name].append(message)
        logger.debug(f'Mock: Published message to queue: {queue_name}')
        return True
    
    def publish_article(self, article_data: Dict[str, Any], event_type: str = 'article.fetched') -> bool:
        message = {
            'event_type': event_type,
            'timestamp': datetime.utcnow().isoformat(),
            'article': article_data,
            'metadata': {
                'source': 'fetcher',
                'version': '1.0'
            }
        }
        
        queue_name = f'articles:{event_type.split(".")[-1]}'
        
        return self.publish(queue_name, message)
    
    def get_messages(self, queue_name: str):
        return self.messages.get(queue_name, [])
    
    def clear(self):
        self.messages = {}
    
    def close(self) -> None:
        self.messages = {}


_message_queue_instance: Optional[MessageQueue] = None


def get_message_queue(config: Config = None, use_mock: bool = False) -> MessageQueue:
    global _message_queue_instance
    
    if _message_queue_instance is None:
        if use_mock:
            _message_queue_instance = MockMessageQueue()
        else:
            _message_queue_instance = RedisMessageQueue(config)
    
    return _message_queue_instance