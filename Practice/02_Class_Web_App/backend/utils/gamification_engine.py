from datetime import datetime, timedelta
from app import db
from models.points import PointsLog
from models.badge import Badge, StudentBadge
from models.attendance import Attendance
from models.submission import Submission

def apply_attendance_points(attendance_record):
    points_map = {
        'present': 2,
        'absent': -1,
        'late': 1,
        'excused': 0
    }
    
    points = points_map.get(attendance_record.status, 0)
    
    if points != 0:
        points_log = PointsLog(
            student_id=attendance_record.student_id,
            source_type='attendance',
            source_id=attendance_record.id,
            points_delta=points,
            reason_text=f'Attendance: {attendance_record.status}'
        )
        db.session.add(points_log)
    
    # Check for badges
    evaluate_badges(attendance_record.student_id)

def update_attendance_points(attendance_record, old_status):
    points_map = {
        'present': 2,
        'absent': -1,
        'late': 1,
        'excused': 0
    }
    
    old_points = points_map.get(old_status, 0)
    new_points = points_map.get(attendance_record.status, 0)
    points_delta = new_points - old_points
    
    if points_delta != 0:
        points_log = PointsLog(
            student_id=attendance_record.student_id,
            source_type='attendance',
            source_id=attendance_record.id,
            points_delta=points_delta,
            reason_text=f'Attendance correction: {old_status} -> {attendance_record.status}'
        )
        db.session.add(points_log)
    
    # Check for badges
    evaluate_badges(attendance_record.student_id)

def apply_activity_points(submission):
    activity = Activity.query.get(submission.activity_id)
    
    # Check if submission is on time
    submission_time = submission.created_at
    is_on_time = submission_time <= activity.due_date
    
    points = activity.points if is_on_time else max(2, activity.points // 2)
    
    points_log = PointsLog(
        student_id=submission.student_id,
        source_type='activity',
        source_id=submission.id,
        points_delta=points,
        reason_text=f'Activity: {activity.title} ({ "on time" if is_on_time else "late" })'
    )
    db.session.add(points_log)
    
    # Check for badges
    evaluate_badges(submission.student_id)

def evaluate_badges(student_id):
    # Check for monthly full attendance badge
    check_monthly_attendance_badge(student_id)
    
    # Check for streak badge
    check_streak_badge(student_id)
    
    # Check for top performer badge (would need to be run at the end of the month)
    # check_top_performer_badge(student_id)

def check_monthly_attendance_badge(student_id):
    now = datetime.now()
    first_day = datetime(now.year, now.month, 1)
    last_day = datetime(now.year, now.month + 1, 1) - timedelta(days=1) if now.month < 12 else datetime(now.year, 12, 31)
    
    # Get all attendance records for this month
    attendances = Attendance.query.filter(
        Attendance.student_id == student_id,
        Attendance.date >= first_day,
        Attendance.date <= last_day
    ).all()
    
    # Check if student has no absences this month
    has_absence = any(a.status == 'absent' for a in attendances)
    
    if not has_absence and len(attendances) > 0:
        badge = Badge.query.filter_by(name='Monthly Star').first()
        
        if badge:
            # Check if student already has this badge for this month
            existing_badge = StudentBadge.query.filter_by(
                student_id=student_id,
                badge_id=badge.id
            ).filter(
                StudentBadge.awarded_at >= first_day
            ).first()
            
            if not existing_badge:
                student_badge = StudentBadge(
                    student_id=student_id,
                    badge_id=badge.id
                )
                db.session.add(student_badge)

def check_streak_badge(student_id):
    # Get last 7 days of attendance
    seven_days_ago = datetime.now().date() - timedelta(days=7)
    
    attendances = Attendance.query.filter(
        Attendance.student_id == student_id,
        Attendance.date >= seven_days_ago,
        Attendance.status == 'present'
    ).all()
    
    # Count consecutive present days
    dates = sorted(set(a.date for a in attendances))
    
    if len(dates) >= 7:
        # Check if we have 7 consecutive days
        current_streak = 0
        max_streak = 0
        current_date = dates[0]
        
        for date in dates:
            if (date - current_date).days <= 1:
                current_streak += 1
            else:
                current_streak = 1
            current_date = date
            max_streak = max(max_streak, current_streak)
        
        if max_streak >= 7:
            badge = Badge.query.filter_by(name='7-Day Streak').first()
            
            if badge:
                # Check if student already has this badge
                existing_badge = StudentBadge.query.filter_by(
                    student_id=student_id,
                    badge_id=badge.id
                ).first()
                
                if not existing_badge:
                    student_badge = StudentBadge(
                        student_id=student_id,
                        badge_id=badge.id
                    )
                    db.session.add(student_badge)