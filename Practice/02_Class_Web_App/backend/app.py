from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    
    from api.auth import auth_bp
    from api.users import users_bp
    from api.attendance import attendance_bp
    from api.activities import activities_bp
    from api.reports import reports_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(attendance_bp, url_prefix='/api/classes')
    app.register_blueprint(activities_bp, url_prefix='/api/activities')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)