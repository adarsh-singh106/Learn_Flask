from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from app.forms import RegistrationForm, LoginForm, RequestResetForm, ResetPasswordForm
from app.models import User
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from app.email import send_verification_email, send_reset_email
from itsdangerous import URLSafeTimedSerializer

auth_bp = Blueprint('auth_bp', __name__)

def get_serializer():
    # FIX: Use the app's secret key for the serializer for better security.
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

# ----------------- REGISTER -----------------
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('auth_bp.dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user = User(email=form.email.data, username=form.username.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        s = get_serializer()
        token = s.dumps(user.email, salt='email-verify')
        send_verification_email(user, token)
        flash('Account created! Check your email to verify.', 'success')
        return redirect(url_for('auth_bp.login'))
    return render_template('register.html', form=form)


# ----------------- VERIFY EMAIL -----------------
@auth_bp.route('/verify/<token>')
def verify_email(token):
    s = get_serializer()
    try:
        email = s.loads(token, salt='email-verify', max_age=3600)
        user = User.query.filter_by(email=email).first_or_404()
        user.is_verified = True
        db.session.commit()
        message = 'Your email has been verified! You can now log in.'
    except:
        message = 'The verification link is invalid or expired.'
    # FIX: Corrected the template name to be more descriptive.
    return render_template('verification_message.html', message=message)

# ----------------- LOGIN -----------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth_bp.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            if not user.is_verified:
                flash('Please verify your email first.', 'warning')
                return redirect(url_for('auth_bp.login'))
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('auth_bp.dashboard'))
        else:
            flash('Login unsuccessful. Check email and password.', 'danger')
    return render_template('login.html', form=form)

# ----------------- LOGOUT -----------------
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth_bp.login'))

# ----------------- DASHBOARD -----------------
@auth_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

# ----------------- PASSWORD RESET REQUEST -----------------
@auth_bp.route('/reset_password', methods=['GET', 'POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('auth_bp.dashboard'))
    form = RequestResetForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            s = get_serializer()
            token = s.dumps(user.email, salt='password-reset')
            send_reset_email(user, token)
            flash('Password reset email sent. Check your inbox.', 'info')
        else:
            flash('Email not found.', 'danger')
        return redirect(url_for('auth_bp.login'))
    return render_template('reset_request.html', form=form)

# ----------------- RESET PASSWORD TOKEN -----------------
@auth_bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_token(token):
    s = get_serializer()
    try:
        email = s.loads(token, salt='password-reset', max_age=3600)
        user = User.query.filter_by(email=email).first_or_404()
    except:
        flash('The reset link is invalid or expired.', 'danger')
        return redirect(url_for('auth_bp.reset_request'))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user.password = hashed_pw
        db.session.commit()
        flash('Your password has been updated!', 'success')
        return redirect(url_for('auth_bp.login'))
    return render_template('reset_token.html', form=form)




# Add a default route for the root URL

@auth_bp.route('/')
def index():
    return redirect(url_for('auth_bp.login'))
