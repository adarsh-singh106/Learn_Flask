from json import loads
import os
from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail

# Loading Env Variable form .env
load_dotenv()

# Creating Instances
db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()

# Redirect to Login Page If user Not autheticated 
# This is Helful in routes for auth user , using DECORATER
login_manager.login_view = 'auth_bp.login'
# Which type or formatting of show message
login_manager.login_message_category = 'info'

# fn to create Flask App
def create_app():
    # creating Flask instance
    app = Flask(__name__)
    
    # Loading Configuration from .env variables
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL','sqlite:///site.db')
    
    # Mail configuration With smtp server of Gmail
    app.config['MAIL_SERVER'] = 'smtp.gmail.com' # FIX: Added a dot to 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD') 
    
    # Intialzing & Connecting It With App
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    
    # registring routes 
    from .routes import auth_bp
    app.register_blueprint(auth_bp)
    
    
    return app