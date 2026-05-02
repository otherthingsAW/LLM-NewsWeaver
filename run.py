from app import create_app
from app.mock_data import init_mock_data
from app.models import db

app = create_app()

with app.app_context():
    db.create_all()
    init_mock_data()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
