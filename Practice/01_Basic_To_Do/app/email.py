from flask import render_template, current_app, url_for
from flask_mail import Message
from app import mail
from threading import Thread

def send_async_email(app, msg):
    """
    Function to send email in a background thread.
    This prevents the app from freezing while the email is being sent.
    """
    with app.app_context():
        mail.send(msg)

def send_email(subject, recipients, html_body):
    """A generic email sending function."""
    app = current_app._get_current_object()
    msg = Message(subject, sender=app.config['MAIL_USERNAME'], recipients=recipients)
    msg.html = html_body
    
    # --- TEMPORARY CHANGE FOR DEBUGGING ---
    # Comment out the background thread to see errors immediately.
    Thread(target=send_async_email, args=(app, msg)).start()

    # Add this line to send the email directly in the main thread.
    mail.send(msg)
    # --- END OF CHANGE ---

def send_verification_email(user, token):
    """Sends the email verification link to a user."""
    verify_url = url_for('auth.verify_email', token=token, _external=True)
    
    send_email(
        subject="[Project Zenith] Verify Your Email Nexus",
        recipients=[user.email],
        html_body=render_template('email/verify_email.html', user=user, verify_url=verify_url)
    )

def send_reset_email(user, token):
    """Sends the password reset link to a user."""
    reset_url = url_for('auth.reset_token', token=token, _external=True)
    
    send_email(
        subject="[Project Zenith] Reset Your Password",
        recipients=[user.email],
        html_body=render_template('email/reset_password.html', user=user, reset_url=reset_url)
    )
