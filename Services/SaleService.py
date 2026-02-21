from Domain import db, Sale, Category
from .BaseService import BaseService
from .BalanceService import BalanceService

class SaleService(BaseService):
    model = Sale

    @classmethod
    def save_sale(cls, sale):
        db.session.add(sale)
        db.session.commit()
        
        # Update category balance (deduction)
        total_kgs = (sale.bags * 50) + sale.kgs
        BalanceService.update_balance(sale.org_id, sale.category_id, sale.price, total_kgs, 'SELL')
        return sale

    @classmethod
    def get_sales_by_date(cls, org_id, selected_date=None):
        query = Sale.query.filter_by(org_id=org_id)
        if selected_date:
            query = query.filter(db.func.date(Sale.date) == selected_date)
        return query.all()
