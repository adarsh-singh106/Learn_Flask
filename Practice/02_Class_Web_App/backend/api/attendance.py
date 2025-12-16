from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app import db
from models.attendance import Attendance
from models.class_ import Class
from models.user import User
from utils.gamification_engine import apply_attendance_points

attendance_bp = Blueprint('attendance', __name__)

@attendance_bp.route('/<int:class_id>/attendance', methods=['POST'])
@jwt_required()
def mark_attendance(class_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only teachers can mark attendance
    if current_user.role != 'teacher':
        return jsonify({'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    subject = data['subject']
    
    for record in data['records']:
        attendance = Attendance(
            class_id=class_id,
            student_id=record['student_id'],
            date=date,
            subject=subject,
            status=record['status'],
            marked_by=current_user_id
        )
        db.session.add(attendance)
        
        # Apply gamification points
        apply_attendance_points(attendance)
    
    db.session.commit()
    
    return jsonify({'message': 'Attendance marked successfully'}), 201

@attendance_bp.route('/<int:class_id>/attendance', methods=['GET'])
@jwt_required()
def get_attendance(class_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Check if user has access to this class
    if current_user.role == 'student' and current_user.class_id != class_id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    start_date = request.args.get('start')
    end_date = request.args.get('end')
    
    query = Attendance.query.filter_by(class_id=class_id)
    
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(Attendance.date >= start_date)
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(Attendance.date <= end_date)
    
    attendance_records = query.all()
    
    # Calculate attendance percentage
    total_days = len(set([r.date for r in attendance_records]))
    present_days = len(set([r.date for r in attendance_records if r.status == 'present']))
    percentage = (present_days / total_days * 100) if total_days > 0 else 0
    
    return jsonify({
        'records': [r.to_dict() for r in attendance_records],
        'percentage': percentage
    }), 200

@attendance_bp.route('/attendance/<int:attendance_id>', methods=['PUT'])
@jwt_required()
def update_attendance(attendance_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only teachers and admins can update attendance
    if current_user.role not in ['teacher', 'admin']:
        return jsonify({'message': 'Unauthorized'}), 403
    
    attendance = Attendance.query.get_or_404(attendance_id)
    data = request.get_json()
    
    old_status = attendance.status
    attendance.status = data['status']
    
    # Update gamification points if status changed
    if old_status != data['status']:
        from utils.gamification_engine import update_attendance_points
        update_attendance_points(attendance, old_status)
    
    db.session.commit()
    
    return jsonify(attendance.to_dict()), 200