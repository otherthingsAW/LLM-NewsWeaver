from flask import Flask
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
    
    with app.app_context():
        db.create_all()
    
    return app
