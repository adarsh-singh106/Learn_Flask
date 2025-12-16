from app import db
from datetime import datetime

class PointsLog(db.Model):
    __tablename__ = 'points_log'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    source_type = db.Column(db.String(50), nullable=False)  # attendance, activity, admin
    source_id = db.Column(db.Integer, nullable=False)  # attendance.id or activity.id
    points_delta = db.Column(db.Integer, nullable=False)
    reason_text = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', foreign_keys=[student_id], backref='points_logs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'source_type': self.source_type,
            'source_id': self.source_id,
            'points_delta': self.points_delta,
            'reason_text': self.reason_text,
            'created_at': self.created_at.isoformat()
        }