from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User # Import the User model to query the database

class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=12)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8, message='Password must be at least 8 characters')])
    confirm = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Create Nexus')

    # --- CUSTOM VALIDATOR FOR USERNAME ---
    # WTForms automatically uses any method with the pattern 'validate_<field_name>'
    # as a custom validator for that field.
    def validate_username(self, username):
        """Checks if the username is already in the database."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is already taken. Please choose a different one.')

    # --- CUSTOM VALIDATOR FOR EMAIL ---
    def validate_email(self, email):
        """Checks if the email is already in the database."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already registered. Please log in.')
    
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Authenticate')
    
class Request_Reset_Password(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Request Reset')
    
class Reset_Password(FlaskForm):
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords do not match')])
    submit = SubmitField('Reset Password')
    
class TaskForm(FlaskForm):
    content = StringField('Task', 
                          validators=[DataRequired()], 
                          render_kw={'placeholder': "Enter a new task..."})
    submit = SubmitField('Add Task')
