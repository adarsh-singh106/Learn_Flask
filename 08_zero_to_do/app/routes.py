from flask import Flask, Blueprint, render_template, request, flash, redirect, url_for, session
from app import db
from app.models import User, Task  # adjust path if needed
from datetime import datetime

todo_bp = Blueprint("todo_bp", __name__)

@todo_bp.route("/", methods=["GET"])
def index():
    return render_template("index.html")

# ---------------- LOGIN ----------------
@todo_bp.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if not user:
            flash("User not found! Please register first.", "warning")
            return redirect(url_for("todo_bp.register"))

        # Plain text check (replace later with hashed check)
        if user.password != password:
            flash("Invalid password!", "danger")
            return redirect(url_for("todo_bp.login"))

        # Store user ID in session
        session["user_id"] = user.id   
        flash("Login successful!", "success")
        return redirect(url_for("todo_bp.dashboard"))

    return render_template("login.html")

# ---------------- REGISTER ----------------
@todo_bp.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get("email")
        password = request.form.get("password")
        confirm = request.form.get("confirm")

        if password != confirm:
            flash("Passwords don't match.", "danger")
            return redirect(url_for("todo_bp.register"))

        user = User.query.filter_by(email=email).first()
        if user:
            flash("User already registered. Go to login.", "warning")
            return redirect(url_for("todo_bp.login"))

        # Save user to database
        new_user = User(
            name=request.form.get("name"),
            username=request.form.get("username"),
            email=email,
            password=password
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("todo_bp.login"))

    return render_template("register.html")

@todo_bp.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == "POST":
        user_id = session.get("user_id")   # get logged in user
        if not user_id:
            flash("Please login first.", "warning")
            return redirect(url_for("todo_bp.login"))

        task_name = request.form.get('task')
        deadline_str = request.form.get("deadline")
        is_done = True if request.form.get("completed") else False

        if not task_name or not deadline_str:
            flash("Task name and deadline are required.", "danger")
            return redirect(url_for("todo_bp.create"))

        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
        except ValueError:
            flash("Invalid date format. Please use YYYY-MM-DD.", "danger")
            return redirect(url_for("todo_bp.create"))

        new_task = Task(
            task_name=task_name,
            deadline=deadline,
            is_done=is_done,
            user_id=user_id
        )
        db.session.add(new_task)
        db.session.commit()

        flash("Task created successfully!", "success")
        return redirect(url_for("todo_bp.dashboard"))

    return render_template("todo.html")

# ---------------- DASHBOARD ----------------
@todo_bp.route('/dashboard', methods=['GET'])
def dashboard():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please login first.", "warning")
        return redirect(url_for("todo_bp.login"))

    # Fetch only the logged-in user's tasks
    tasks = Task.query.filter_by(user_id=user_id).all()

    return render_template("dashboard.html", tasks=tasks)
