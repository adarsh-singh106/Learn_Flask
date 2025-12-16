from flask_mail import Message
from app import mail
from flask import url_for, current_app

def send_verification_email(user, token):
    # Creates a new email message.
    msg = Message('Verify Your Account', sender=current_app.config['MAIL_USERNAME'], recipients=[user.email])
    # Builds a full URL pointing to your verification route.
    link = url_for('auth_bp.verify_email', token=token, _external=True)
    msg.body = f'Click this link to verify your account: {link}'
    mail.send(msg)

def send_reset_email(user, token):
    msg = Message('Password Reset Request', sender=current_app.config['MAIL_USERNAME'], recipients=[user.email])
    link = url_for('auth_bp.reset_token', token=token, _external=True)
    msg.body = f'Click this link to reset your password: {link}'
    mail.send(msg)