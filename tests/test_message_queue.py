import pytest
import json
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from app.queue import get_message_queue
from app.queue.message_queue import (
    MessageQueue,
    RedisMessageQueue,
    MockMessageQueue
)


class TestMockMessageQueue:
    def test_init(self):
        mq = MockMessageQueue()
        assert mq.messages == {}
    
    def test_publish(self):
        mq = MockMessageQueue()
        message = {'key': 'value', 'number': 123}
        
        result = mq.publish('test_queue', message)
        
        assert result is True
        assert 'test_queue' in mq.messages
        assert len(mq.messages['test_queue']) == 1
        assert mq.messages['test_queue'][0] == message
    
    def test_publish_multiple(self):
        mq = MockMessageQueue()
        
        for i in range(5):
            mq.publish('test_queue', {'index': i})
        
        assert len(mq.messages['test_queue']) == 5
        assert mq.messages['test_queue'][2]['index'] == 2
    
    def test_publish_article(self):
        mq = MockMessageQueue()
        article_data = {
            'id': 1,
            'title': 'Test Article',
            'url': 'http://test.com/article',
            'content': 'Article content'
        }
        
        result = mq.publish_article(article_data, 'article.fetched')
        
        assert result is True
        assert 'articles:fetched' in mq.messages
        assert len(mq.messages['articles:fetched']) == 1
        
        published_message = mq.messages['articles:fetched'][0]
        assert published_message['event_type'] == 'article.fetched'
        assert 'timestamp' in published_message
        assert published_message['article'] == article_data
        assert published_message['metadata']['source'] == 'fetcher'
    
    def test_get_messages(self):
        mq = MockMessageQueue()
        mq.publish('queue1', {'msg': 1})
        mq.publish('queue1', {'msg': 2})
        mq.publish('queue2', {'msg': 3})
        
        assert mq.get_messages('queue1') == [{'msg': 1}, {'msg': 2}]
        assert mq.get_messages('queue2') == [{'msg': 3}]
        assert mq.get_messages('nonexistent') == []
    
    def test_clear(self):
        mq = MockMessageQueue()
        mq.publish('queue1', {'msg': 1})
        mq.publish('queue2', {'msg': 2})
        
        mq.clear()
        
        assert mq.messages == {}
    
    def test_close(self):
        mq = MockMessageQueue()
        mq.publish('queue1', {'msg': 1})
        
        mq.close()
        
        assert mq.messages == {}


class TestRedisMessageQueue:
    @pytest.fixture
    def mq(self):
        return RedisMessageQueue()
    
    def test_init(self):
        mq = RedisMessageQueue()
        assert mq._redis is None
        assert mq._connected is False
    
    @patch('redis.from_url')
    def test_get_redis_success(self, mock_redis_from_url, mq):
        mock_redis = Mock()
        mock_redis_from_url.return_value = mock_redis
        
        redis = mq._get_redis()
        
        assert redis == mock_redis
        assert mq._connected is True
        mock_redis_from_url.assert_called_once()
    
    @patch('redis.from_url')
    def test_get_redis_import_error(self, mock_redis_from_url, mq):
        mock_redis_from_url.side_effect = ImportError('No module named redis')
        
        redis = mq._get_redis()
        
        assert redis is None
        assert mq._connected is False
    
    @patch('redis.from_url')
    def test_get_redis_connection_error(self, mock_redis_from_url, mq):
        mock_redis_from_url.side_effect = Exception('Connection refused')
        
        redis = mq._get_redis()
        
        assert redis is None
        assert mq._connected is False
    
    @patch.object(RedisMessageQueue, '_get_redis')
    def test_publish_not_connected(self, mock_get_redis, mq):
        mock_get_redis.return_value = None
        
        result = mq.publish('test_queue', {'key': 'value'})
        
        assert result is False
    
    @patch.object(RedisMessageQueue, '_get_redis')
    def test_publish_success(self, mock_get_redis, mq):
        mock_redis = Mock()
        mock_redis.lpush.return_value = 1
        mock_get_redis.return_value = mock_redis
        
        message = {'key': 'value', 'timestamp': datetime(2026, 5, 1, 12, 0, 0)}
        result = mq.publish('test_queue', message)
        
        assert result is True
        
        call_args = mock_redis.lpush.call_args
        assert call_args[0][0] == 'test_queue'
        
        published_message = json.loads(call_args[0][1])
        assert published_message['key'] == 'value'
        assert '2026-05-01T12:00:00' in published_message['timestamp']
    
    @patch.object(RedisMessageQueue, '_get_redis')
    def test_publish_article(self, mock_get_redis, mq):
        mock_redis = Mock()
        mock_redis.lpush.return_value = 1
        mock_get_redis.return_value = mock_redis
        
        article_data = {
            'id': 1,
            'title': 'Test Article',
            'url': 'http://test.com/article'
        }
        
        result = mq.publish_article(article_data, 'article.fetched')
        
        assert result is True
        
        call_args = mock_redis.lpush.call_args
        assert call_args[0][0] == 'articles:fetched'
        
        published_message = json.loads(call_args[0][1])
        assert published_message['event_type'] == 'article.fetched'
        assert published_message['article']['title'] == 'Test Article'
    
    @patch.object(RedisMessageQueue, '_get_redis')
    def test_publish_exception(self, mock_get_redis, mq):
        mock_redis = Mock()
        mock_redis.lpush.side_effect = Exception('Redis error')
        mock_get_redis.return_value = mock_redis
        
        result = mq.publish('test_queue', {'key': 'value'})
        
        assert result is False
    
    @patch.object(RedisMessageQueue, '_get_redis')
    def test_close(self, mock_get_redis, mq):
        mock_redis = Mock()
        mock_get_redis.return_value = mock_redis
        
        mq._get_redis()
        mq.close()
        
        mock_redis.close.assert_called_once()
        assert mq._redis is None
        assert mq._connected is False


class TestGetMessageQueue:
    def test_get_message_queue_mock(self):
        mq = get_message_queue(use_mock=True)
        assert isinstance(mq, MockMessageQueue)
    
    def test_get_message_queue_singleton(self):
        mq1 = get_message_queue(use_mock=True)
        mq2 = get_message_queue(use_mock=True)
        
        assert mq1 is mq2