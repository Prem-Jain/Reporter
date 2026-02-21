from .DB import db
from datetime import datetime

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_id = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    agent = db.relationship('Agent', backref='reports')  # ✅ HBM Equivalent

    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    category = db.relationship('Category', backref='reports')  # ✅ HBM Equivalent

    price = db.Column(db.Integer, nullable=False)
    bags = db.Column(db.Integer, nullable=False)
    kgs = db.Column(db.Integer, nullable=False)