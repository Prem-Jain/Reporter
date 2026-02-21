from Domain import db

class BaseService:
    model = None

    @classmethod
    def save(cls, obj):
        db.session.add(obj)
        db.session.commit()
        return obj

    @classmethod
    def get_all(cls, org_id=None):
        if org_id:
            return cls.model.query.filter_by(org_id=org_id).all()
        return cls.model.query.all()

    @classmethod
    def get_by_id(cls, obj_id, org_id=None):
        query = cls.model.query.filter_by(id=obj_id)
        if org_id:
            query = query.filter_by(org_id=org_id)
        return query.first()

    @classmethod
    def delete(cls, obj_id, org_id=None):
        obj = cls.get_by_id(obj_id, org_id)
        if obj:
            db.session.delete(obj)
            db.session.commit()
            return True
        return False
