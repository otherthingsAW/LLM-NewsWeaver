from flask import Blueprint, request, jsonify, current_app
from app.models import db, Newsletter
from datetime import datetime

newsletters_bp = Blueprint('newsletters', __name__)


@newsletters_bp.route('/', methods=['GET'])
def get_newsletters():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', current_app.config.get('NEWSLETTERS_PER_PAGE', 10), type=int)
    cursor = request.args.get('cursor', None)
    order = request.args.get('order', 'desc', type=str)
    
    if per_page < 1 or per_page > 100:
        return jsonify({
            'success': False,
            'error': 'per_page must be between 1 and 100'
        }), 400
    
    if order not in ['asc', 'desc']:
        return jsonify({
            'success': False,
            'error': 'order must be "asc" or "desc"'
        }), 400
    
    query = Newsletter.query
    
    if cursor:
        try:
            cursor_id = int(cursor)
            if order == 'desc':
                query = query.filter(Newsletter.id <= cursor_id)
            else:
                query = query.filter(Newsletter.id >= cursor_id)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'Invalid cursor format'
            }), 400
    
    if order == 'desc':
        query = query.order_by(Newsletter.id.desc())
    else:
        query = query.order_by(Newsletter.id.asc())
    
    newsletters = query.limit(per_page + 1).all()
    
    has_more = len(newsletters) > per_page
    if has_more:
        newsletters = newsletters[:per_page]
    
    data = [newsletter.to_dict() for newsletter in newsletters]
    
    response = {
        'success': True,
        'data': data,
        'pagination': {
            'has_more': has_more,
            'count': len(data),
            'per_page': per_page,
            'order': order
        }
    }
    
    if cursor:
        response['pagination']['cursor'] = cursor
    
    if has_more and data:
        if order == 'desc':
            next_cursor = data[-1]['id'] - 1
        else:
            next_cursor = data[-1]['id'] + 1
        response['pagination']['next_cursor'] = next_cursor
    
    if not cursor:
        total = Newsletter.query.count()
        total_pages = (total + per_page - 1) // per_page
        response['pagination']['page'] = page
        response['pagination']['total'] = total
        response['pagination']['total_pages'] = total_pages
    
    return jsonify(response), 200


@newsletters_bp.route('/<int:newsletter_id>', methods=['GET'])
def get_newsletter(newsletter_id):
    newsletter = Newsletter.query.get_or_404(newsletter_id)
    
    return jsonify({
        'success': True,
        'data': newsletter.to_dict()
    }), 200
