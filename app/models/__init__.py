from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class RSSFeed(db.Model):
    __tablename__ = 'rss_feeds'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500), nullable=False, unique=True)
    description = db.Column(db.String(500), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    last_fetched_at = db.Column(db.DateTime, nullable=True)
    fetch_status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    articles = db.relationship('Article', backref='feed', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'url': self.url,
            'description': self.description,
            'is_active': self.is_active,
            'last_fetched_at': self.last_fetched_at.isoformat() if self.last_fetched_at else None,
            'fetch_status': self.fetch_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Article(db.Model):
    __tablename__ = 'articles'
    
    id = db.Column(db.Integer, primary_key=True)
    feed_id = db.Column(db.Integer, db.ForeignKey('rss_feeds.id'), nullable=False)
    
    guid = db.Column(db.String(500), nullable=False)
    title = db.Column(db.String(500), nullable=False)
    url = db.Column(db.String(1000), nullable=False)
    author = db.Column(db.String(200), nullable=True)
    
    summary = db.Column(db.Text, nullable=True)
    content = db.Column(db.Text, nullable=True)
    raw_html = db.Column(db.Text, nullable=True)
    
    published_at = db.Column(db.DateTime, nullable=True)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    _tags = db.Column('tags', db.Text, nullable=True)
    _extra_metadata = db.Column('extra_metadata', db.Text, nullable=True)
    
    status = db.Column(db.String(20), default='fetched')
    processing_status = db.Column(db.String(20), default='pending')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def tags(self):
        if self._tags:
            try:
                return json.loads(self._tags)
            except (json.JSONDecodeError, TypeError):
                return []
        return []
    
    @tags.setter
    def tags(self, value):
        if value is None:
            self._tags = None
        else:
            self._tags = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    
    @property
    def extra_metadata(self):
        if self._extra_metadata:
            try:
                return json.loads(self._extra_metadata)
            except (json.JSONDecodeError, TypeError):
                return {}
        return {}
    
    @extra_metadata.setter
    def extra_metadata(self, value):
        if value is None:
            self._extra_metadata = None
        else:
            self._extra_metadata = json.dumps(value, ensure_ascii=False)
    
    @staticmethod
    def get_by_guid(guid: str):
        return Article.query.filter_by(guid=guid).first()
    
    @staticmethod
    def get_by_url(url: str):
        return Article.query.filter_by(url=url).first()
    
    @staticmethod
    def guid_exists(guid: str) -> bool:
        return Article.query.filter_by(guid=guid).first() is not None
    
    def to_dict(self, include_content: bool = True):
        result = {
            'id': self.id,
            'feed_id': self.feed_id,
            'guid': self.guid,
            'title': self.title,
            'url': self.url,
            'author': self.author,
            'summary': self.summary,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'fetched_at': self.fetched_at.isoformat() if self.fetched_at else None,
            'tags': self.tags,
            'status': self.status,
            'processing_status': self.processing_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_content:
            result['content'] = self.content
            result['raw_html'] = self.raw_html
            result['extra_metadata'] = self.extra_metadata
        
        return result


class UserSettings(db.Model):
    __tablename__ = 'user_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    email_frequency = db.Column(db.String(20), default='weekly')
    email_time = db.Column(db.String(10), default='09:00')
    email_day = db.Column(db.String(10), default='monday')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email_frequency': self.email_frequency,
            'email_time': self.email_time,
            'email_day': self.email_day,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Newsletter(db.Model):
    __tablename__ = 'newsletters'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    cover_image = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sent_at = db.Column(db.DateTime, nullable=True)
    article_count = db.Column(db.Integer, default=0)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'summary': self.summary,
            'cover_image': self.cover_image,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'article_count': self.article_count
        }
