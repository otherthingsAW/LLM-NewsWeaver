import pytest
import json
from app.models import db, UserSettings


class TestSettingsAPI:
    def test_get_settings_empty(self, client):
        response = client.get('/api/settings/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['email_frequency'] == 'weekly'
        assert data['data']['email_time'] == '09:00'
        assert data['data']['email_day'] == 'monday'
    
    def test_get_settings_with_existing(self, client, app):
        with app.app_context():
            settings = UserSettings(
                email_frequency='daily',
                email_time='10:30',
                email_day='friday'
            )
            db.session.add(settings)
            db.session.commit()
        
        response = client.get('/api/settings/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['email_frequency'] == 'daily'
        assert data['data']['email_time'] == '10:30'
        assert data['data']['email_day'] == 'friday'
    
    def test_update_settings_frequency_daily(self, client, app):
        with app.app_context():
            settings = UserSettings()
            db.session.add(settings)
            db.session.commit()
        
        response = client.put(
            '/api/settings/',
            json={
                'email_frequency': 'daily'
            },
            content_type='application/json'
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['email_frequency'] == 'daily'
    
    def test_update_settings_frequency_weekly(self, client, app):
        with app.app_context():
            settings = UserSettings(email_frequency='daily')
            db.session.add(settings)
            db.session.commit()
        
        response = client.put(
            '/api/settings/',
            json={
                'email_frequency': 'weekly'
            },
            content_type='application/json'
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['email_frequency'] == 'weekly'
    
    def test_update_settings_invalid_frequency(self, client):
        response = client.put(
            '/api/settings/',
            json={
                'email_frequency': 'monthly'
            },
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'Invalid frequency' in data['error']
    
    def test_update_settings_time_valid(self, client, app):
        with app.app_context():
            settings = UserSettings()
            db.session.add(settings)
            db.session.commit()
        
        valid_times = ['00:00', '09:30', '12:00', '18:45', '23:59']
        for time_str in valid_times:
            response = client.put(
                '/api/settings/',
                json={
                    'email_time': time_str
                },
                content_type='application/json'
            )
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] == True
            assert data['data']['email_time'] == time_str
    
    def test_update_settings_time_invalid(self, client):
        invalid_times = ['25:00', '00:60', 'abc', '12:34:56', '99:99', '-1:00']
        for time_str in invalid_times:
            response = client.put(
                '/api/settings/',
                json={
                    'email_time': time_str
                },
                content_type='application/json'
            )
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] == False
            assert 'Invalid time format' in data['error']
    
    def test_update_settings_day_valid(self, client, app):
        with app.app_context():
            settings = UserSettings()
            db.session.add(settings)
            db.session.commit()
        
        valid_days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for day in valid_days:
            response = client.put(
                '/api/settings/',
                json={
                    'email_day': day
                },
                content_type='application/json'
            )
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] == True
            assert data['data']['email_day'] == day
    
    def test_update_settings_day_invalid(self, client):
        invalid_days = ['mondays', 'tues', 'weekend', '123', '']
        for day in invalid_days:
            response = client.put(
                '/api/settings/',
                json={
                    'email_day': day
                },
                content_type='application/json'
            )
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] == False
            assert 'Invalid day' in data['error']
    
    def test_update_settings_all_fields(self, client, app):
        with app.app_context():
            settings = UserSettings()
            db.session.add(settings)
            db.session.commit()
        
        response = client.put(
            '/api/settings/',
            json={
                'email_frequency': 'daily',
                'email_time': '14:30',
                'email_day': 'wednesday'
            },
            content_type='application/json'
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['email_frequency'] == 'daily'
        assert data['data']['email_time'] == '14:30'
        assert data['data']['email_day'] == 'wednesday'
    
    def test_update_settings_empty_data(self, client):
        response = client.put(
            '/api/settings/',
            json=None,
            content_type='application/json'
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] == False
        assert 'No data provided' in data['error']
