from flask import render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.main import main # Import the blueprint object
from app.forms import TaskForm
from app.models import Task, User
from app import db

# ----------------- DASHBOARD & ADD TASK -----------------
@main.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    """
    This is the main view for a logged-in user.
    It displays their tasks and handles the creation of new tasks.
    """
    form = TaskForm()
    
    # Handle new task creation
    if form.validate_on_submit():
        # Create a new Task object and link it to the current user
        task = Task(content=form.content.data, author=current_user)
        db.session.add(task)
        db.session.commit()
        flash('Your new task has been added to the cosmos.', 'success')
        # Redirect to the same page to prevent form resubmission on refresh
        return redirect(url_for('main.dashboard'))
        
    # Query all tasks for the current user to display them
    # We order by date_created to show the newest tasks first
    tasks = Task.query.filter_by(author=current_user).order_by(Task.date_created.desc()).all()
    
    return render_template('main/dashboard.html', form=form, tasks=tasks, title="Dashboard")

# ----------------- COMPLETE TASK -----------------
@main.route('/complete/<int:task_id>')
@login_required
def complete_task(task_id):
    """Marks a specific task as complete."""
    task = Task.query.get_or_404(task_id)
    
    # Security Check: Ensure the task belongs to the current user
    if task.author != current_user:
        abort(403) # Forbidden error
        
    task.is_completed = True
    db.session.commit()
    flash('A task has been completed. A new star shines in your constellation!', 'info')
    return redirect(url_for('main.dashboard'))

# ----------------- DELETE TASK -----------------
@main.route('/delete/<int:task_id>')
@login_required
def delete_task(task_id):
    """Deletes a specific task."""
    task = Task.query.get_or_404(task_id)

    # Security Check: Ensure the task belongs to the current user
    if task.author != current_user:
        abort(403) # Forbidden error

    db.session.delete(task)
    db.session.commit()
    flash('A task has been removed from your nexus.', 'info')
    return redirect(url_for('main.dashboard'))
