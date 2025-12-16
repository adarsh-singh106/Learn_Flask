from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Creating an Instance of DB
db = SQLAlchemy()

def create_app():
    # Creating Instance of Flask
    app = Flask(__name__)

    # Configure the Scrent Key And DataBase URI
    app.config['SECRET_KEY'] = "MAI_NHI_DUNGA"
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    # Connecting DB With Our app
    db.init_app(app)
    from . import models
    # Connections And BluePrint
    from .routes import todo_bp
    app.register_blueprint(todo_bp)

    return app
