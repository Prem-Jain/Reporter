from .DB import db
from datetime import datetime

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_id = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    category = db.relationship('Category', backref='sales')
    
    customer_name = db.Column(db.String(200), nullable=True)
    price = db.Column(db.Integer, nullable=False)
    bags = db.Column(db.Integer, nullable=False)
    kgs = db.Column(db.Integer, nullable=False)
