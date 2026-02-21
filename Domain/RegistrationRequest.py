from .DB import db
from datetime import datetime

class RegistrationRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_name = db.Column(db.String(200), nullable=False)
    admin_username = db.Column(db.String(100), nullable=False)
    admin_password_hash = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='PENDING') # PENDING, APPROVED, REJECTED
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
