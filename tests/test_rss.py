import pytest
import json
from app.models import db, RSSFeed


class TestRSSAPI:
    def test_get_all_rss_feeds_empty(self, client):
        response = client.get('/api/rss/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data'] == []
    
    def test_get_all_rss_feeds_with_data(self, client, app):
        with app.app_context():
            feed1 = RSSFeed(name='Test Feed 1', url='https://test1.com/rss')
            feed2 = RSSFeed(name='Test Feed 2', url='https://test2.com/rss')
            db.session.add_all([feed1, feed2])
            db.session.commit()
        
        response = client.get('/api/rss/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert len(data['data']) == 2
        assert data['data'][0]['name'] == 'Test Feed 2'
        assert data['data'][1]['name'] == 'Test Feed 1'
    
    def test_get_rss_feed_by_id(self, client, app):
        with app.app_context():
            feed = RSSFeed(name='Test Feed', url='https://test.com/rss', description='Test description')
            db.session.add(feed)
            db.session.commit()
            feed_id = feed.id
        
        response = client.get(f'/api/rss/{feed_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == 'Test Feed'
        assert data['data']['url'] == 'https://test.com/rss'
        assert data['data']['description'] == 'Test description'
    
    def test_get_rss_feed_not_found(self, client):
        response = client.get('/api/rss/999')
        assert response.status_code == 404
    
    def test_create_rss_feed_success(self, client):
        response = client.post(
            '/api/rss/',
            json={
                'name': 'New Feed',
                'url': 'https://newfeed.com/rss',
                'description': 'New feed description'
            },
            content_type='application/json'
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == 'New Feed'
        assert data['data']['url'] == 'https://newfeed.com/rss'
        assert data['data']['description'] == 'New feed description'
        assert data['data']['is_active'] == True
    
    def test_create_rss_feed_missing_name(self, client):
        response = client.post(
            '/api/rss/',
            json={
                'url': 'https://newfeed.com/rss'
            },
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Missing required field: name' in data['error']
    
    def test_create_rss_feed_missing_url(self, client):
        response = client.post(
            '/api/rss/',
            json={
                'name': 'New Feed'
            },
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Missing required field: url' in data['error']
    
    def test_create_rss_feed_empty_name(self, client):
        response = client.post(
            '/api/rss/',
            json={
                'name': '',
                'url': 'https://newfeed.com/rss'
            },
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Missing required field: name' in data['error']
    
    def test_create_rss_feed_name_too_long(self, client):
        long_name = 'A' * 101
        response = client.post(
            '/api/rss/',
            json={
                'name': long_name,
                'url': 'https://newfeed.com/rss'
            },
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'less than 100 characters' in data['error']
    
    def test_create_rss_feed_duplicate_url(self, client, app):
        with app.app_context():
            feed = RSSFeed(name='Existing Feed', url='https://existing.com/rss')
            db.session.add(feed)
            db.session.commit()
        
        response = client.post(
            '/api/rss/',
            json={
                'name': 'New Feed',
                'url': 'https://existing.com/rss'
            },
            content_type='application/json'
        )
        assert response.status_code == 409
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'already exists' in data['error']
    
    def test_update_rss_feed_success(self, client, app):
        with app.app_context():
            feed = RSSFeed(name='Original Name', url='https://original.com/rss', description='Original description')
            db.session.add(feed)
            db.session.commit()
            feed_id = feed.id
        
        response = client.put(
            f'/api/rss/{feed_id}',
            json={
                'name': 'Updated Name',
                'description': 'Updated description',
                'is_active': False
            },
            content_type='application/json'
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == 'Updated Name'
        assert data['data']['url'] == 'https://original.com/rss'
        assert data['data']['description'] == 'Updated description'
        assert data['data']['is_active'] == False
    
    def test_update_rss_feed_not_found(self, client):
        response = client.put(
            '/api/rss/999',
            json={
                'name': 'Updated Name'
            },
            content_type='application/json'
        )
        assert response.status_code == 404
    
    def test_update_rss_feed_duplicate_url(self, client, app):
        with app.app_context():
            feed1 = RSSFeed(name='Feed 1', url='https://feed1.com/rss')
            feed2 = RSSFeed(name='Feed 2', url='https://feed2.com/rss')
            db.session.add_all([feed1, feed2])
            db.session.commit()
            feed1_id = feed1.id
        
        response = client.put(
            f'/api/rss/{feed1_id}',
            json={
                'url': 'https://feed2.com/rss'
            },
            content_type='application/json'
        )
        assert response.status_code == 409
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'already exists' in data['error']
    
    def test_delete_rss_feed_success(self, client, app):
        with app.app_context():
            feed = RSSFeed(name='Feed to Delete', url='https://delete.com/rss')
            db.session.add(feed)
            db.session.commit()
            feed_id = feed.id
        
        response = client.delete(f'/api/rss/{feed_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'deleted' in data['message']
        
        get_response = client.get(f'/api/rss/{feed_id}')
        assert get_response.status_code == 404
    
    def test_delete_rss_feed_not_found(self, client):
        response = client.delete('/api/rss/999')
        assert response.status_code == 404
