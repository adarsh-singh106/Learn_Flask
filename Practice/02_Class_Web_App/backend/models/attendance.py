from app import db
from datetime import datetime

class Attendance(db.Model):
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # present, absent, late, excused
    marked_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # teacher_id
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', foreign_keys=[student_id], backref='attendances')
    
    def to_dict(self):
        return {
            'id': self.id,
            'class_id': self.class_id,
            'student_id': self.student_id,
            'date': self.date.isoformat(),
            'subject': self.subject,
            'status': self.status,
            'marked_by': self.marked_by,
            'created_at': self.created_at.isoformat()
        }