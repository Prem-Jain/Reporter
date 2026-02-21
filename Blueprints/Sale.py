from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from Domain import Sale, Category, db
from Services.SaleService import SaleService
from Services.CategoryService import CategoryService
from Services.BalanceService import BalanceService
from datetime import datetime
import Routes

saleBlueprint = Blueprint('sale', __name__)

@saleBlueprint.route('/', methods=['GET'])
@login_required
def manage_sales():
    org_id = current_user.org_id
    categories = CategoryService.get_all(org_id)
    selected_date = request.args.get('date')
    sales = SaleService.get_sales_by_date(org_id, selected_date)
    return render_template(Routes.SALE, categories=categories, sales=sales)

@saleBlueprint.route('/batch', methods=['POST'])
@login_required
def batch_save():
    data = request.get_json()
    if not data or 'sales' not in data:
        return jsonify({"error": "Invalid data"}), 400

    sale_date = data.get('date')
    if not sale_date:
        return jsonify({"error": "Date is required"}), 400

    sales_to_save = data['sales']
    saved_count = 0
    org_id = current_user.org_id
    sale_date_obj = datetime.strptime(sale_date, '%Y-%m-%d')

    for s_data in sales_to_save:
        if not s_data.get('category_id'):
            continue
            
        new_sale = Sale(
            date=sale_date_obj,
            org_id=org_id,
            category_id=int(s_data['category_id']),
            customer_name=s_data.get('customer_name', ''),
            price=int(s_data.get('price', 0)),
            bags=int(s_data.get('bags', 0)),
            kgs=int(s_data.get('kgs', 0))
        )
        SaleService.save_sale(new_sale)
        saved_count += 1

    if saved_count > 0:
        return jsonify({"message": f"Successfully saved {saved_count} sales"}), 200
    return jsonify({"error": "No valid sales to save"}), 400

@saleBlueprint.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_sale(id):
    org_id = current_user.org_id
    sale = SaleService.get_by_id(id, org_id)
    if sale:
        # Reverse sell action
        total_kgs = (sale.bags * 50) + sale.kgs
        BalanceService.update_balance(org_id, sale.category_id, sale.price, total_kgs, 'BUY') # Reverse sell is like a buy
        SaleService.delete(id, org_id)
        flash("Sale deleted successfully!", "success")
    else:
        flash("Sale not found or access denied!", "danger")
    return redirect(url_for('sale.manage_sales'))
