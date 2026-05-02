import pytest
import json
from datetime import datetime
from app.models import db, RSSFeed, Article


class TestArticleModel:
    def test_create_article(self, app):
        with app.app_context():
            feed = RSSFeed(
                name='Test Feed',
                url='http://test.com/rss'
            )
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid-123',
                title='Test Article',
                url='http://test.com/article',
                author='Test Author',
                summary='Test summary',
                content='Test content',
                published_at=datetime(2026, 5, 1, 12, 0, 0),
                tags=['Technology', 'Python'],
                status='fetched',
                processing_status='pending'
            )
            db.session.add(article)
            db.session.commit()
            
            assert article.id is not None
            assert article.feed_id == feed.id
            assert article.guid == 'test-guid-123'
            assert article.title == 'Test Article'
            assert article.url == 'http://test.com/article'
            assert article.author == 'Test Author'
            assert article.summary == 'Test summary'
            assert article.content == 'Test content'
            assert article.published_at == datetime(2026, 5, 1, 12, 0, 0)
            assert article.tags == ['Technology', 'Python']
            assert article.status == 'fetched'
            assert article.processing_status == 'pending'
    
    def test_article_tags_property(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article'
            )
            
            article.tags = ['Tag1', 'Tag2', 'Tag3']
            db.session.add(article)
            db.session.commit()
            
            db.session.refresh(article)
            assert article.tags == ['Tag1', 'Tag2', 'Tag3']
            assert article._tags == '["Tag1","Tag2","Tag3"]'
    
    def test_article_tags_default_empty(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article'
            )
            db.session.add(article)
            db.session.commit()
            
            assert article.tags == []
    
    def test_article_extra_metadata_property(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article'
            )
            
            article.extra_metadata = {
                'source': 'fetcher',
                'version': '1.0',
                'extracted': True
            }
            db.session.add(article)
            db.session.commit()
            
            db.session.refresh(article)
            assert article.extra_metadata['source'] == 'fetcher'
            assert article.extra_metadata['version'] == '1.0'
            assert article.extra_metadata['extracted'] is True
    
    def test_article_extra_metadata_default_empty(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article'
            )
            db.session.add(article)
            db.session.commit()
            
            assert article.extra_metadata == {}
    
    def test_get_by_guid(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='unique-guid-123',
                title='Test Article',
                url='http://test.com/article'
            )
            db.session.add(article)
            db.session.commit()
            
            found = Article.get_by_guid('unique-guid-123')
            assert found is not None
            assert found.guid == 'unique-guid-123'
            
            not_found = Article.get_by_guid('non-existent-guid')
            assert not_found is None
    
    def test_get_by_url(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/unique-article'
            )
            db.session.add(article)
            db.session.commit()
            
            found = Article.get_by_url('http://test.com/unique-article')
            assert found is not None
            assert found.url == 'http://test.com/unique-article'
            
            not_found = Article.get_by_url('http://test.com/non-existent')
            assert not_found is None
    
    def test_guid_exists(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='existing-guid',
                title='Test Article',
                url='http://test.com/article'
            )
            db.session.add(article)
            db.session.commit()
            
            assert Article.guid_exists('existing-guid') is True
            assert Article.guid_exists('non-existing-guid') is False
    
    def test_to_dict(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article',
                author='Test Author',
                summary='Test summary',
                content='Test content',
                raw_html='<html></html>',
                published_at=datetime(2026, 5, 1, 12, 0, 0),
                tags=['Tag1', 'Tag2']
            )
            article.extra_metadata = {'key': 'value'}
            db.session.add(article)
            db.session.commit()
            
            result = article.to_dict(include_content=True)
            
            assert result['id'] == article.id
            assert result['feed_id'] == feed.id
            assert result['guid'] == 'test-guid'
            assert result['title'] == 'Test Article'
            assert result['url'] == 'http://test.com/article'
            assert result['author'] == 'Test Author'
            assert result['summary'] == 'Test summary'
            assert result['content'] == 'Test content'
            assert result['raw_html'] == '<html></html>'
            assert result['published_at'] == '2026-05-01T12:00:00'
            assert result['tags'] == ['Tag1', 'Tag2']
            assert result['extra_metadata'] == {'key': 'value'}
    
    def test_to_dict_without_content(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article',
                content='Large content here',
                raw_html='<html>Large HTML</html>'
            )
            db.session.add(article)
            db.session.commit()
            
            result = article.to_dict(include_content=False)
            
            assert 'content' not in result
            assert 'raw_html' not in result
            assert 'extra_metadata' not in result
            assert result['title'] == 'Test Article'
    
    def test_rss_feed_articles_relationship(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article1 = Article(
                feed_id=feed.id,
                guid='guid1',
                title='Article 1',
                url='http://test.com/article1'
            )
            article2 = Article(
                feed_id=feed.id,
                guid='guid2',
                title='Article 2',
                url='http://test.com/article2'
            )
            db.session.add_all([article1, article2])
            db.session.commit()
            
            db.session.refresh(feed)
            assert len(feed.articles) == 2
            assert feed.articles[0].title in ['Article 1', 'Article 2']
            assert feed.articles[1].title in ['Article 1', 'Article 2']
    
    def test_article_cascade_delete(self, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='http://test.com/rss')
            db.session.add(feed)
            db.session.commit()
            
            article = Article(
                feed_id=feed.id,
                guid='test-guid',
                title='Test Article',
                url='http://test.com/article'
            )
            db.session.add(article)
            db.session.commit()
            
            article_id = article.id
            
            db.session.delete(feed)
            db.session.commit()
            
            assert Article.query.get(article_id) is None