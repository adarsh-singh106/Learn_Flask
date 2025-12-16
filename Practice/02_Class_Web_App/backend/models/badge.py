from app import db
from datetime import datetime

class Badge(db.Model):
    __tablename__ = 'badges'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    icon_path = db.Column(db.String(200))
    criteria_json = db.Column(db.Text)  # JSON string of criteria
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon_path': self.icon_path,
            'criteria_json': self.criteria_json,
            'created_at': self.created_at.isoformat()
        }

class StudentBadge(db.Model):
    __tablename__ = 'student_badges'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    awarded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', foreign_keys=[student_id], backref='student_badges')
    badge = db.relationship('Badge', foreign_keys=[badge_id], backref='student_badges')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'badge_id': self.badge_id,
            'awarded_at': self.awarded_at.isoformat()
        }