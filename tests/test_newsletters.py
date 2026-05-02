import pytest
import json
from datetime import datetime, timedelta
from app.models import db, Newsletter


class TestNewslettersAPI:
    def test_get_newsletters_empty(self, client):
        response = client.get('/api/newsletters/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data'] == []
        assert data['pagination']['total'] == 0
        assert data['pagination']['total_pages'] == 0
    
    def test_get_newsletters_with_data(self, client, app):
        with app.app_context():
            for i in range(5):
                newsletter = Newsletter(
                    title=f'Newsletter {i+1}',
                    summary=f'Summary for newsletter {i+1}',
                    article_count=i+1
                )
                db.session.add(newsletter)
            db.session.commit()
        
        response = client.get('/api/newsletters/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert len(data['data']) == 5
        assert data['pagination']['total'] == 5
        assert data['pagination']['total_pages'] == 1
        assert data['pagination']['has_more'] == False
        
        assert data['data'][0]['title'] == 'Newsletter 5'
        assert data['data'][4]['title'] == 'Newsletter 1'
    
    def test_get_newsletters_pagination(self, client, app):
        with app.app_context():
            for i in range(25):
                newsletter = Newsletter(
                    title=f'Newsletter {i+1}',
                    summary=f'Summary for newsletter {i+1}',
                    article_count=i+1
                )
                db.session.add(newsletter)
            db.session.commit()
        
        response = client.get('/api/newsletters/?page=1&per_page=10')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert len(data['data']) == 10
        assert data['pagination']['page'] == 1
        assert data['pagination']['total'] == 25
        assert data['pagination']['total_pages'] == 3
        assert data['pagination']['has_more'] == True
        assert data['pagination']['next_cursor'] == 15
        
        assert data['data'][0]['title'] == 'Newsletter 25'
        assert data['data'][9]['title'] == 'Newsletter 16'
        
        response2 = client.get('/api/newsletters/?page=2&per_page=10')
        data2 = json.loads(response2.data)
        assert len(data2['data']) == 10
        assert data2['pagination']['page'] == 2
        assert data2['data'][0]['title'] == 'Newsletter 15'
        assert data2['data'][9]['title'] == 'Newsletter 6'
        
        response3 = client.get('/api/newsletters/?page=3&per_page=10')
        data3 = json.loads(response3.data)
        assert len(data3['data']) == 5
        assert data3['pagination']['page'] == 3
        assert data3['pagination']['has_more'] == False
        assert data3['data'][0]['title'] == 'Newsletter 5'
        assert data3['data'][4]['title'] == 'Newsletter 1'
    
    def test_get_newsletters_cursor_based(self, client, app):
        with app.app_context():
            for i in range(15):
                newsletter = Newsletter(
                    title=f'Newsletter {i+1}',
                    summary=f'Summary for newsletter {i+1}',
                    article_count=i+1
                )
                db.session.add(newsletter)
            db.session.commit()
        
        response1 = client.get('/api/newsletters/?per_page=5')
        assert response1.status_code == 200
        data1 = json.loads(response1.data)
        assert len(data1['data']) == 5
        assert data1['pagination']['has_more'] == True
        assert data1['pagination']['next_cursor'] == 10
        assert data1['data'][0]['title'] == 'Newsletter 15'
        assert data1['data'][4]['title'] == 'Newsletter 11'
        
        response2 = client.get(f'/api/newsletters/?cursor={data1["pagination"]["next_cursor"]}&per_page=5')
        data2 = json.loads(response2.data)
        assert len(data2['data']) == 5
        assert data2['pagination']['cursor'] == 10
        assert data2['pagination']['has_more'] == True
        assert data2['pagination']['next_cursor'] == 5
        assert data2['data'][0]['title'] == 'Newsletter 10'
        assert data2['data'][4]['title'] == 'Newsletter 6'
        
        response3 = client.get(f'/api/newsletters/?cursor={data2["pagination"]["next_cursor"]}&per_page=5')
        data3 = json.loads(response3.data)
        assert len(data3['data']) == 5
        assert data3['pagination']['cursor'] == 5
        assert data3['pagination']['has_more'] == False
        assert data3['data'][0]['title'] == 'Newsletter 5'
        assert data3['data'][4]['title'] == 'Newsletter 1'
    
    def test_get_newsletters_order_asc(self, client, app):
        with app.app_context():
            for i in range(5):
                newsletter = Newsletter(
                    title=f'Newsletter {i+1}',
                    summary=f'Summary for newsletter {i+1}',
                    article_count=i+1
                )
                db.session.add(newsletter)
            db.session.commit()
        
        response = client.get('/api/newsletters/?order=asc')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data'][0]['title'] == 'Newsletter 1'
        assert data['data'][4]['title'] == 'Newsletter 5'
    
    def test_get_newsletters_invalid_per_page(self, client):
        response = client.get('/api/newsletters/?per_page=0')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'per_page must be between 1 and 100' in data['error']
        
        response2 = client.get('/api/newsletters/?per_page=101')
        assert response2.status_code == 400
        data2 = json.loads(response2.data)
        assert data2['success'] == False
    
    def test_get_newsletters_invalid_order(self, client):
        response = client.get('/api/newsletters/?order=invalid')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'order must be "asc" or "desc"' in data['error']
    
    def test_get_newsletters_invalid_cursor(self, client):
        response = client.get('/api/newsletters/?cursor=abc')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Invalid cursor format' in data['error']
    
    def test_get_newsletter_by_id(self, client, app):
        with app.app_context():
            newsletter = Newsletter(
                title='Test Newsletter',
                summary='This is a test newsletter summary',
                cover_image='https://example.com/image.jpg',
                article_count=10
            )
            db.session.add(newsletter)
            db.session.commit()
            newsletter_id = newsletter.id
        
        response = client.get(f'/api/newsletters/{newsletter_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['title'] == 'Test Newsletter'
        assert data['data']['summary'] == 'This is a test newsletter summary'
        assert data['data']['cover_image'] == 'https://example.com/image.jpg'
        assert data['data']['article_count'] == 10
    
    def test_get_newsletter_not_found(self, client):
        response = client.get('/api/newsletters/999')
        assert response.status_code == 404
