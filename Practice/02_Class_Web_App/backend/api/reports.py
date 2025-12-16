from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import csv
import io
from app import db
from models.attendance import Attendance
from models.activity import Activity
from models.submission import Submission
from models.class_ import Class
from models.user import User

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/attendance-export', methods=['GET'])
@jwt_required()
def export_attendance():
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only teachers and admins can export data
    if current_user.role not in ['teacher', 'admin']:
        return jsonify({'message': 'Unauthorized'}), 403
    
    class_id = request.args.get('class_id')
    start_date = request.args.get('start')
    end_date = request.args.get('end')
    format = request.args.get('format', 'csv')
    
    if not class_id:
        return jsonify({'message': 'class_id is required'}), 400
    
    query = Attendance.query.filter_by(class_id=class_id)
    
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(Attendance.date >= start_date)
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(Attendance.date <= end_date)
    
    attendance_records = query.all()
    
    if format == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Date', 'Student', 'Subject', 'Status', 'Marked By'])
        
        # Write data
        for record in attendance_records:
            student = User.query.get(record.student_id)
            marked_by = User.query.get(record.marked_by)
            writer.writerow([
                record.date,
                student.name,
                record.subject,
                record.status,
                marked_by.name
            ])
        
        output.seek(0)
        
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'attendance_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    
    return jsonify({'message': 'Unsupported format'}), 400

@reports_bp.route('/activity-participation', methods=['GET'])
@jwt_required()
def activity_participation():
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    
    # Only teachers and admins can view reports
    if current_user.role not in ['teacher', 'admin']:
        return jsonify({'message': 'Unauthorized'}), 403
    
    class_id = request.args.get('class_id')
    activity_id = request.args.get('activity_id')
    
    if not class_id and not activity_id:
        return jsonify({'message': 'class_id or activity_id is required'}), 400
    
    if activity_id:
        activity = Activity.query.get_or_404(activity_id)
        submissions = Submission.query.filter_by(activity_id=activity_id).all()
    else:
        activities = Activity.query.filter_by(class_id=class_id).all()
        activity_ids = [a.id for a in activities]
        submissions = Submission.query.filter(Submission.activity_id.in_(activity_ids)).all()
    
    # Calculate participation stats
    total_students = User.query.filter_by(class_id=class_id, role='student').count() if class_id else 0
    submitted_count = len(submissions)
    accepted_count = len([s for s in submissions if s.status == 'accepted'])
    
    return jsonify({
        'total_students': total_students,
        'submitted_count': submitted_count,
        'accepted_count': accepted_count,
        'participation_rate': (submitted_count / total_students * 100) if total_students > 0 else 0
    }), 200