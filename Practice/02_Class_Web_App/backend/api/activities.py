from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app import db
from models.activity import Activity
from models.submission import Submission
from models.class_ import Class
from models.user import User
from utils.storage import save_uploaded_file

activities_bp = Blueprint('activities', __name__)

@activities_bp.route('/', methods=['POST'])
@jwt_required()
def create_activity():
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only teachers can create activities
    if current_user.role != 'teacher':
        return jsonify({'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    activity = Activity(
        class_id=data['class_id'],
        title=data['title'],
        description=data.get('description'),
        created_by=current_user_id,
        due_date=datetime.strptime(data['due_date'], '%Y-%m-%d'),
        points=data.get('points', 0)
    )
    
    db.session.add(activity)
    db.session.commit()
    
    return jsonify(activity.to_dict()), 201

@activities_bp.route('/<int:activity_id>', methods=['GET'])
@jwt_required()
def get_activity(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    
    return jsonify(activity.to_dict()), 200

@activities_bp.route('/<int:activity_id>/submit', methods=['POST'])
@jwt_required()
def submit_activity(activity_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only students can submit activities
    if current_user.role != 'student':
        return jsonify({'message': 'Unauthorized'}), 403
    
    activity = Activity.query.get_or_404(activity_id)
    
    # Check if student is in the same class as the activity
    if current_user.class_id != activity.class_id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    submission_text = request.form.get('submission_text')
    file = request.files.get('submission_file')
    
    file_path = None
    if file:
        file_path = save_uploaded_file(file, 'submissions')
    
    submission = Submission(
        activity_id=activity_id,
        student_id=current_user_id,
        submission_text=submission_text,
        submission_file_path=file_path,
        status='pending'
    )
    
    db.session.add(submission)
    db.session.commit()
    
    return jsonify(submission.to_dict()), 201

@activities_bp.route('/submissions/<int:submission_id>/grade', methods=['PUT'])
@jwt_required()
def grade_submission(submission_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only teachers can grade submissions
    if current_user.role != 'teacher':
        return jsonify({'message': 'Unauthorized'}), 403
    
    submission = Submission.query.get_or_404(submission_id)
    data = request.get_json()
    
    submission.status = data['status']
    submission.awarded_points = data.get('awarded_points', 0)
    submission.verified_by = current_user_id
    
    # Apply gamification points if submission is accepted
    if data['status'] == 'accepted':
        from utils.gamification_engine import apply_activity_points
        apply_activity_points(submission)
    
    db.session.commit()
    
    return jsonify(submission.to_dict()), 200