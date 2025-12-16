from flask import render_template, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.forms import RegisterForm, LoginForm, Request_Reset_Password, Reset_Password
from app.models import User
from app import db
from itsdangerous import URLSafeTimedSerializer

# CORRECTED: Import the blueprint object from the __init__.py file
from app.auth import auth
# CORRECTED: Import the email sending functions
from app.email import send_verification_email, send_reset_email


def get_serializer():
    """Creates a serializer instance with the app's secret key."""
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

# The landing page route is better suited for the 'main' blueprint
# but is kept here for simplicity if you prefer a single entry point.
@auth.route('/')
def index():
    """Renders the main landing page."""
    return render_template('index.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(email=form.email.data, username=form.username.data)
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        s = get_serializer()
        token = s.dumps(user.email, salt='email-verify')
        send_verification_email(user, token)
        
        flash('Your nexus has been created! Please check your email to verify your account.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/auth_page.html', form=form, title="Create Your Nexus")

# ... (verify_email, login, logout routes remain the same) ...

@auth.route('/verify/<token>')
def verify_email(token):
    if current_user.is_authenticated and current_user.is_verified:
        return redirect(url_for('main.dashboard'))

    s = get_serializer()
    try:
        email = s.loads(token, salt='email-verify', max_age=3600)
        user = User.query.filter_by(email=email).first_or_404()
        if user.is_verified:
            flash('Your account has already been verified. Please log in.', 'info')
            return redirect(url_for('auth.login'))
        user.is_verified = True
        db.session.commit()
        flash('Your email has been successfully verified! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
    except Exception:
        flash('The verification link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.login'))

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            if not user.is_verified:
                flash('Please verify your email address to continue.', 'warning')
                return redirect(url_for('auth.login'))
            
            login_user(user, remember=form.remember.data)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Authentication failed. Please check your credentials.', 'danger')
            
    return render_template('auth/auth_page.html', form=form, title="Authenticate Nexus")

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been successfully logged out.', 'info')
    return redirect(url_for('auth.login'))

@auth.route('/reset_password', methods=['GET', 'POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    # CORRECTED: Use the correct form name
    form = Request_Reset_Password()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            s = get_serializer()
            token = s.dumps(user.email, salt='password-reset')
            send_reset_email(user, token)
        flash('If a nexus with that email exists, a reset link has been dispatched.', 'info')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/auth_page.html', form=form, title="Request Password Reset")

@auth.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    s = get_serializer()
    try:
        email = s.loads(token, salt='password-reset', max_age=3600)
        user = User.query.filter_by(email=email).first_or_404()
    except Exception:
        flash('The reset link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.reset_request'))

    # CORRECTED: Use the correct form name
    form = Reset_Password()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash('Your password has been updated successfully!', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/auth_page.html', form=form, title="Set Your New Password")
