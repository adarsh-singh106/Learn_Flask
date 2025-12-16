# ===================================================================================
# Project Zenith - models.py (Annotated Mind Map)
# ===================================================================================
# This file defines the architectural blueprint for our application's data.
# Each class represents a table in our database.
# ===================================================================================

from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# --- DOUBT: What does this @login_manager function do? ---
# EXPLANATION: This is a "user loader" function required by Flask-Login.
# When a user is logged in, their `id` is stored in a session cookie in their browser.
# On subsequent requests, Flask-Login retrieves this `id` and uses this function
# to load the actual User object from the database into memory.
# This allows you to use `current_user` in your templates and routes.
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- DOUBT: What is UserMixin for? ---
# EXPLANATION: UserMixin is a helper class from Flask-Login. It provides default
# implementations for the properties that Flask-Login expects user objects to have,
# such as `is_authenticated`, `is_active`, `is_anonymous`, and `get_id()`.
# Inheriting from it saves you from writing that boilerplate code yourself.
class User(db.Model, UserMixin):
    # --- DOUBT: Is using `__tablename__` good practice? ---
    # EXPLANATION: Yes, it's an industry-best practice. It explicitly sets the table name
    # in the database to 'users'. This is better than relying on SQLAlchemy's default
    # (which would be 'user'), because it's unambiguous and allows you to follow
    # different naming conventions for your Python classes (CamelCase) and your
    # database tables (snake_case, plural).
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    username = db.Column(db.String(150), unique=True, nullable=False)

    # --- DOUBT: Do I need to make sure password_hash is not empty? ---
    # EXPLANATION: Yes. Setting `nullable=False` is the database-level guarantee.
    # While your application logic (forms, etc.) should always provide a hash, this
    # constraint provides a final, unbreakable safety net. It prevents any possibility
    # of a user being created without a password, ensuring data integrity.
    password_hash = db.Column(db.String(150), nullable=False)

    # --- DOUBT: Do I need a separate `is_verified` column? ---
    # EXPLANATION: Yes. `is_verified` (which you manage) tracks if a user has proven
    # they own their email. `is_authenticated` (from UserMixin) tracks if a user
    # is currently logged in. They are two different and important concepts.
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    
    # --- DOUBT: What is `backref`? ---
    # EXPLANATION: `backref` is a powerful shortcut. It creates a "two-way street".
    # 1. The `tasks` property lets you go from a User to their Tasks (e.g., `my_user.tasks`).
    # 2. The `backref='author'` automatically adds an `.author` property to the Task model,
    #    letting you go from a Task back to its User (e.g., `my_task.author`).
    tasks = db.relationship('Task', backref='author', lazy=True)
    
    # --- DOUBT: Is it good practice to write password logic here? ---
    # EXPLANATION: Yes, this is the best practice (Encapsulation). The User model
    # should be responsible for handling its own data. Your routes shouldn't know
    # *how* to hash a password; they should just tell the User object *to set* a password.
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)

    # --- DOUBT: Is the default datetime in India or somewhere else? ---
    # EXPLANATION: It is in UTC (Coordinated Universal Time). This is a critical
    # industry standard. You ALWAYS store timestamps in UTC on the backend.
    # You then convert it to the user's local timezone (like IST) on the
    # frontend (in the template) when you display it.
    date_created = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    due_date = db.Column(db.DateTime, nullable=True)
    
    # --- DOUBT: Why is the ForeignKey 'users.id' in lowercase? ---
    # EXPLANATION: The ForeignKey refers to the actual DATABASE table name, not the
    # Python class name. Because we defined `__tablename__ = 'users'` in the User
    # class, the table is named 'users' (lowercase, plural). Therefore, this key
    # must point to the 'id' column of the 'users' table.
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

