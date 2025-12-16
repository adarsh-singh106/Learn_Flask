from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length

class form:
    def __init__(self):
        self.name = StringField("Full Name",validators=[DataRequired()])
        self.email = StringField("Email",validators=[DataRequired(),Email()])
        self.password = PasswordField("PassWord",validators=[DataRequired().Length(min=8)])
        submit = SubmitField("Register")