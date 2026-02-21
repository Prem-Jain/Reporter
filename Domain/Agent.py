from .DB import db

class Agent(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_id = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=False)
    agentNum = db.Column(db.String(50), nullable=False)
    agentName = db.Column(db.String(200), nullable=False)
