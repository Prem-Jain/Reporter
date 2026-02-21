from flask_login import UserMixin
from .DB import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    
    org_id = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=True) # Null for SUPER_ADMIN
    role = db.Column(db.String(20), default='USER') # SUPER_ADMIN, ORG_ADMIN, USER
    is_active = db.Column(db.Boolean, default=True)
    
    # Role Constants
    ROLE_SUPER_ADMIN = 'SUPER_ADMIN'
    ROLE_ORG_ADMIN = 'ORG_ADMIN'
    ROLE_USER = 'USER'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
