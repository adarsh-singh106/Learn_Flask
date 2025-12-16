# Importing necessary modules
import os
from dotenv import load_dotenv  # For loading environment variables
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail

# Load environment variables from .env file
load_dotenv()

# Creating Instance of Database
db = SQLAlchemy()
# Creating Instance of Login Manager
login_manager = LoginManager()
# Creating Instance of Mail for Email Verification 
mail = Mail()

# Redirect to login page if user is not authenticated
login_manager.login_view = 'auth_bp.login'

login_manager.login_message_category = 'info' # Category for flash messages

# Function to create Flask application
def create_app():

    # Creating instance of Flask application
    app = Flask(__name__)
    
    # Load configuration from environment variables
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///site.db')
    ''' Here, if DATABASE_URL exists, it will use that.
    If not, it will fall back to SQLite (site.db).
    '''

    # Mail configuration With smtp server of Gmail
    app.config['MAIL_SERVER'] = 'smtp.gmail.com' # FIX: Added a dot to 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')  

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    '''init_app(app) registers the extension with your Flask app, so that SQLAlchemy, 
    Flask-Login, and Flask-Mail know how to work inside your project'''

    # Import and register the blueprint
    from .routes import auth_bp
    app.register_blueprint(auth_bp)
    '''Your version ("auth_bp") is not wrong. It just means you’ll call it "auth_bp.something"
      instead of "auth.something" in url_for'''

    return app

