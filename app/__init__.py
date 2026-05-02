from datetime import datetime
from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.models import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    CORS(app)
    
    from app.controllers.rss import rss_bp
    from app.controllers.settings import settings_bp
    from app.controllers.newsletters import newsletters_bp
    
    app.register_blueprint(rss_bp, url_prefix='/api/rss')
    app.register_blueprint(settings_bp, url_prefix='/api/settings')
    app.register_blueprint(newsletters_bp, url_prefix='/api/newsletters')
    
    @app.route('/')
    def index():
        return jsonify({
            'name': 'LLM-NewsWeaver API',
            'version': '1.0.0',
            'description': 'A modular automated newsletter platform API',
            'endpoints': {
                'rss': '/api/rss/',
                'settings': '/api/settings/',
                'newsletters': '/api/newsletters/'
            },
            'documentation': {
                'rss_management': {
                    'GET /api/rss/': 'Get all RSS feeds',
                    'GET /api/rss/<id>': 'Get RSS feed by ID',
                    'POST /api/rss/': 'Create new RSS feed',
                    'PUT /api/rss/<id>': 'Update RSS feed',
                    'DELETE /api/rss/<id>': 'Delete RSS feed'
                },
                'settings': {
                    'GET /api/settings/': 'Get user settings',
                    'PUT /api/settings/': 'Update user settings'
                },
                'newsletters': {
                    'GET /api/newsletters/': 'Get newsletters (supports pagination and cursor)',
                    'GET /api/newsletters/<id>': 'Get newsletter by ID',
                    'pagination_params': {
                        'page': 'Page number (default: 1)',
                        'per_page': 'Items per page (default: 10, max: 100)',
                        'cursor': 'Cursor ID for infinite scroll',
                        'order': 'Sort order (asc/desc, default: desc)'
                    }
                }
            }
        })
    
    @app.route('/health')
    def health():
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat()
        })
    
    with app.app_context():
        db.create_all()
    
    return app
