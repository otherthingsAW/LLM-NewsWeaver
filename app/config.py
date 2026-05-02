import os
from datetime import datetime


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'llm-newsweaver-secret-key-2026'
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///llm_newsweaver.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    NEWSLETTERS_PER_PAGE = 10
    
    @staticmethod
    def init_app(app):
        pass
