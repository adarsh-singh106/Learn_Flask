from ast import Str
from logging import PlaceHolder
from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField
from wtforms.validators import DataRequired,Email,EqualTo,Length

class RegisterForm(FlaskForm):
    email = StringField('Email' ,validators=[DataRequired(),Email()],render_kw={'placeholder':"Enter Valid Email"})
    username = StringField('Username',validators=[DataRequired(),Length(min=8),Length(max=16)],render_kw={"placeholder":"Enter Username"})
    password = PasswordField('Password',validators=[DataRequired(),Length(min=6 ,max=20,message='PassWord Length min:6 & max:20')])
    confirm = PasswordField('Confirm Password',validators=[DataRequired(),EqualTo('password')])
    submit = SubmitField('Register')
    
class LoginForm(FlaskForm):
    email = StringField('Email',validators=[DataRequired(),Email()])
    password = PasswordField('Password',validators=[DataRequired()]) 
    # Pass length is already is 8-16 if they are a valid User 
    submit = SubmitField("Login")
    
class RequestReset(FlaskForm):
    email = StringField('Email',validators=[DataRequired(),Email()])
    submit = SubmitField('Reset Password')
    
class ResetPassword(FlaskForm):
    password = PasswordField('Password',validators=[DataRequired(),Length(min=6,max=20,message="Password size in (6-20)")])
    confirm = PasswordField('Confirm Password',validators=[DataRequired(),EqualTo('password',message='Password Must Match')])
    submit = SubmitField('Reset Password')