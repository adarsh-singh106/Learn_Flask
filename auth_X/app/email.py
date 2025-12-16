from flask_mail import Message
from app import mail
from flask import url_for,current_app
def send_verification_email(user,token):
    # Creates a new email message
    msg = Message('Verify Your Account',sender=current_app.config['MAIL_USERNAME'],recipients=[user.email])
    link = url_for('auth_bp.verify_email',token=token,_external=True)
    msg.body = f"Click This Link To verify Your account : {link}"
    mail.send(msg)
    
def send_reset_email(user,token):
    msg = Message("Password Reset Request",sender=current_app.config['MAIL_USERNAME'],recipients=[user.email])
    link = url_for('auth_bp.reset_token',token=token,_external=True)
    msg.body = f"Click This Link To Reset Your Password : {link}"
    mail.send(msg)