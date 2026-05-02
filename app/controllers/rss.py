from flask import Blueprint, request, jsonify
from app.models import db, RSSFeed
from sqlalchemy.exc import IntegrityError

rss_bp = Blueprint('rss', __name__)


@rss_bp.route('/', methods=['GET'])
def get_all_rss_feeds():
    feeds = RSSFeed.query.order_by(RSSFeed.created_at.desc(), RSSFeed.id.desc()).all()
    return jsonify({
        'success': True,
        'data': [feed.to_dict() for feed in feeds]
    }), 200


@rss_bp.route('/<int:feed_id>', methods=['GET'])
def get_rss_feed(feed_id):
    feed = RSSFeed.query.get_or_404(feed_id)
    return jsonify({
        'success': True,
        'data': feed.to_dict()
    }), 200


@rss_bp.route('/', methods=['POST'])
def create_rss_feed():
    data = request.get_json()
    
    if not data:
        return jsonify({
            'success': False,
            'error': 'No data provided'
        }), 400
    
    required_fields = ['name', 'url']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    if len(data['name']) > 100:
        return jsonify({
            'success': False,
            'error': 'Name must be less than 100 characters'
        }), 400
    
    if len(data['url']) > 500:
        return jsonify({
            'success': False,
            'error': 'URL must be less than 500 characters'
        }), 400
    
    try:
        new_feed = RSSFeed(
            name=data['name'],
            url=data['url'],
            description=data.get('description'),
            is_active=data.get('is_active', True)
        )
        db.session.add(new_feed)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': new_feed.to_dict(),
            'message': 'RSS feed created successfully'
        }), 201
    
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'RSS feed with this URL already exists'
        }), 409


@rss_bp.route('/<int:feed_id>', methods=['PUT'])
def update_rss_feed(feed_id):
    feed = RSSFeed.query.get_or_404(feed_id)
    data = request.get_json()
    
    if not data:
        return jsonify({
            'success': False,
            'error': 'No data provided'
        }), 400
    
    if 'name' in data:
        if len(data['name']) > 100:
            return jsonify({
                'success': False,
                'error': 'Name must be less than 100 characters'
            }), 400
        feed.name = data['name']
    
    if 'url' in data:
        if len(data['url']) > 500:
            return jsonify({
                'success': False,
                'error': 'URL must be less than 500 characters'
            }), 400
        feed.url = data['url']
    
    if 'description' in data:
        if data['description'] and len(data['description']) > 500:
            return jsonify({
                'success': False,
                'error': 'Description must be less than 500 characters'
            }), 400
        feed.description = data['description']
    
    if 'is_active' in data:
        feed.is_active = data['is_active']
    
    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'data': feed.to_dict(),
            'message': 'RSS feed updated successfully'
        }), 200
    
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'RSS feed with this URL already exists'
        }), 409


@rss_bp.route('/<int:feed_id>', methods=['DELETE'])
def delete_rss_feed(feed_id):
    feed = RSSFeed.query.get_or_404(feed_id)
    
    try:
        db.session.delete(feed)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'RSS feed deleted successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
