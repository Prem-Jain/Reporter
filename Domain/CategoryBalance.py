from .DB import db

class CategoryBalance(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_id = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=False)
    
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False, unique=True)
    category = db.relationship('Category', backref=db.backref('balance', uselist=False))
    
    total_kgs = db.Column(db.Float, default=0.0)
    total_value = db.Column(db.Float, default=0.0)
    average_price = db.Column(db.Float, default=0.0)
