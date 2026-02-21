from .DB import db

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_id = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=False)
    categoryCode = db.Column(db.String(50), nullable=False)
    categoryName = db.Column(db.String(200), nullable=False)