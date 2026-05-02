from flask import Blueprint, request, jsonify
from app.models import db, UserSettings

settings_bp = Blueprint('settings', __name__)

VALID_FREQUENCIES = ['daily', 'weekly']
VALID_DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


def validate_time_format(time_str):
    if not time_str:
        return False
    parts = time_str.split(':')
    if len(parts) != 2:
        return False
    try:
        hour = int(parts[0])
        minute = int(parts[1])
        return 0 <= hour < 24 and 0 <= minute < 60
    except ValueError:
        return False


@settings_bp.route('/', methods=['GET'])
def get_settings():
    settings = UserSettings.query.first()
    
    if not settings:
        settings = UserSettings()
        db.session.add(settings)
        db.session.commit()
    
    return jsonify({
        'success': True,
        'data': settings.to_dict()
    }), 200


@settings_bp.route('/', methods=['PUT'])
def update_settings():
    settings = UserSettings.query.first()
    
    if not settings:
        settings = UserSettings()
        db.session.add(settings)
    
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({
            'success': False,
            'error': 'No data provided'
        }), 400
    
    if 'email_frequency' in data:
        if data['email_frequency'] not in VALID_FREQUENCIES:
            return jsonify({
                'success': False,
                'error': f'Invalid frequency. Must be one of: {VALID_FREQUENCIES}'
            }), 400
        settings.email_frequency = data['email_frequency']
    
    if 'email_time' in data:
        if not validate_time_format(data['email_time']):
            return jsonify({
                'success': False,
                'error': 'Invalid time format. Must be HH:MM (24-hour format)'
            }), 400
        settings.email_time = data['email_time']
    
    if 'email_day' in data:
        if data['email_day'] not in VALID_DAYS:
            return jsonify({
                'success': False,
                'error': f'Invalid day. Must be one of: {VALID_DAYS}'
            }), 400
        settings.email_day = data['email_day']
    
    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'data': settings.to_dict(),
            'message': 'Settings updated successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
