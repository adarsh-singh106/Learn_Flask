from flask import Blueprint,render_template,redirect,url_for,flash,request,current_app
from app.forms import LoginForm,RegisterForm,RequestReset,ResetPassword
from app import db
from app.models import User
from app.email import send_reset_email,send_verification_email
from werkzeug.security import generate_password_hash,check_password_hash
from flask_login import login_user ,logout_user,current_user,login_required
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

# Creating Autheticating BP
auth_bp = Blueprint('auth_bp',__name__)

# Signed token Genrator to prevent info leaks
def get_serializer():
    # Use apps secret key for better security
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

# Endpoint - 1 : Register
@auth_bp.route('/register',methods=['GET','POST'])
def register():
    # Check-1 : is_authenticated ?
    if current_user.is_authenticated:
        return redirect(url_for('auth_bp.dashboard'))
    # Now we know user do not exist , let him register
    form = RegisterForm()
    if form.validate_on_submit(): # Checks If Request == POST
        hashed_pw = generate_password_hash(form.password.data)
        user = User(email = form.email.data,
                    username = form.username.data,
                    password = hashed_pw)
        
        # if Email already exist in DB
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.','danger')
            return redirect(url_for('auth_bp.register'))

        db.session.add(user)
        db.session.commit()
        s = get_serializer()
        token = s.dumps(user.email,salt='email-verify')
        send_verification_email(user,token)
        flash('Check your email to verify.','success')
        return redirect(url_for('auth_bp.login'))
    return render_template('register.html',form=form)

# Endpoint - 2 : Verification 
@auth_bp.route('/verify/<token>')
def verify_email(token):
    s = get_serializer()
    try:
        email = s.loads(token,salt='email-verify',max_age=300)
        user = User.query.filter_by(email=email).first_or_404()
        if user.is_verified:
            message = "Your email is already verified. You can log in now."
        else:
            user.is_verified = True
            db.session.commit()
            message = 'Your Email has been Verified! you can Login Now'
    except SignatureExpired:
        message = "Link expired. Please request a new verification link."
    except BadSignature:
        message = "Invalid link."
    return render_template('verification_message.html', message=message)

# Endpoint - 3 : Login
@auth_bp.route('/login',methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth_bp.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user =User.query.filter_by(email=form.email.data).first()
        # If user exists and password matches → success candidate.
        # Password comparison is done using check_password_hash 
        # (good practice, never store plain text
        if user and check_password_hash(user.password,form.password.data):
            if not user.is_verified:
                flash('Please Verify Your Email first.')
                return redirect(url_for('auth_bp.login'))
            login_user(user)
            flash('logged in successfully ! ','success')
            return redirect(url_for('auth_bp.dashboard'))
        else:
            flash('Login Unsuccessful. Check email and Passworrd','danger')
    return render_template('login.html',form=form)

# Endpoint - 4 : Logout
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.','info')
    return redirect(url_for('auth_bp.login'))

# Endpoint - 5 : Dashboard
@auth_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

# Endpoint - 6 : PW reset
@auth_bp.route('/reset_password',methods=['GET','POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('auth_bp.dashboard'))
    form = RequestReset()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user :
            s= get_serializer()
            token = s.dumps(user.email,salt='password-reset')
            send_reset_email(user,token)
            flash('Password reset email sent.Check Your Inbox','info')
        else:
            flash('Email not Found','danger')
        return redirect(url_for('auth_bp.login'))
    return render_template('reset_request.html',form=form)

# Endpoint - 7 : reset token
@auth_bp.route('/reset_password/<token>',methods=['GET','POST'])
def reset_token(token):
    s = get_serializer()
    try:
        email = s.loads(token,salt='password-reset',max_age=360)
        user = User.query.filter_by(email=email).first_or_404()
    except:
        flash('The reset link is invalid or Expired','danger')
        return redirect(url_for('auth_bp.reset_request'))
    form = ResetPassword()
    
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user.password = hashed_pw
        db.session.commit()
        flash('Your Password has been Updated!','success')
        return redirect(url_for('auth_bp.login'))
    
    return render_template('reset_token.html',form=form)

@auth_bp.route('/')
def index():
    return redirect(url_for('auth_bp.login'))
