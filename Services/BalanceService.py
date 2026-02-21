from Domain import db, CategoryBalance, Report, Sale

class BalanceService:
    @classmethod
    def get_balance(cls, org_id, category_id):
        balance = CategoryBalance.query.filter_by(org_id=org_id, category_id=category_id).first()
        if not balance:
            balance = CategoryBalance(org_id=org_id, category_id=category_id)
            db.session.add(balance)
            db.session.commit()
        return balance

    @classmethod
    def update_balance(cls, org_id, category_id, price, kgs, action_type):
        """
        action_type: 'BUY' (Entry/Report) or 'SELL' (Sale)
        """
        balance = cls.get_balance(org_id, category_id)
        
        value = (price * kgs) / 100
        
        if action_type == 'BUY':
            balance.total_kgs += kgs
            balance.total_value += value
        elif action_type == 'SELL':
            balance.total_kgs -= kgs
            balance.total_value -= value
            
        if balance.total_kgs > 0:
            balance.average_price = round(balance.total_value / balance.total_kgs, 4)
        else:
            balance.average_price = 0
            
        db.session.commit()
        return balance

    @classmethod
    def get_all_balances(cls, org_id):
        return CategoryBalance.query.filter_by(org_id=org_id).all()
