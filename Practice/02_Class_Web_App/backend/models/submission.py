from app import db
from datetime import datetime

class Submission(db.Model):
    __tablename__ = 'submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    submission_text = db.Column(db.Text)
    submission_file_path = db.Column(db.String(300))
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected
    awarded_points = db.Column(db.Integer, default=0)
    verified_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', foreign_keys=[student_id], backref='submissions')
    
    def to_dict(self):
        return {
            'id': self.id,
            'activity_id': self.activity_id,
            'student_id': self.student_id,
            'submission_text': self.submission_text,
            'submission_file_path': self.submission_file_path,
            'status': self.status,
            'awarded_points': self.awarded_points,
            'verified_by': self.verified_by,
            'created_at': self.created_at.isoformat()
        }