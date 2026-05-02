import os


class TestConfig:
    SECRET_KEY = 'test-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    NEWSLETTERS_PER_PAGE = 10
    TESTING = True
    
    CELERY_BROKER_URL = 'redis://localhost:6379/1'
    CELERY_RESULT_BACKEND = 'redis://localhost:6379/1'
    
    FEED_FETCH_INTERVAL = 3600
    REQUEST_TIMEOUT = 10
    MAX_RETRIES = 2
    RETRY_DELAY = 2
    
    USER_AGENT = 'Test User Agent'
