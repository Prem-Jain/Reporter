from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify
from datetime import datetime
from flask_login import login_required, current_user
from Domain import Report, db
from Forms import ReportForm
from Services.ReportService import ReportService
from Services.AgentService import AgentService
from Services.CategoryService import CategoryService
from Services.BalanceService import BalanceService
import Routes

reportBlueprint = Blueprint('report', __name__)

@reportBlueprint.route('/batch', methods=['POST'])
@login_required
def batch_save():
    data = request.get_json()
    if not data or 'reports' not in data:
        return jsonify({"error": "Invalid data"}), 400

    report_date = data.get('date')
    if not report_date:
        return jsonify({"error": "Date is required"}), 400

    reports_to_save = data['reports']
    saved_count = 0
    org_id = current_user.org_id

    try:
        report_date_obj = datetime.strptime(report_date, '%Y-%m-%d')
    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    for r_data in reports_to_save:
        if not r_data.get('agent_id') or not r_data.get('category_id'):
            continue
            
        new_report = Report(
            date=report_date_obj,
            agent_id=int(r_data['agent_id']),
            category_id=int(r_data['category_id']),
            price=int(r_data.get('price', 0)),
            bags=int(r_data.get('bags', 0)),
            kgs=int(r_data.get('kgs', 0)),
            org_id=org_id
        )
        ReportService.save(new_report)
        
        # Update category balance
        total_kgs = (new_report.bags * 50) + new_report.kgs
        BalanceService.update_balance(org_id, new_report.category_id, new_report.price, total_kgs, 'BUY')
        
        saved_count += 1

    if saved_count > 0:
        return jsonify({"message": f"Successfully saved {saved_count} reports"}), 200
    return jsonify({"error": "No valid reports to save"}), 400

@reportBlueprint.route('/', methods=['GET', 'POST'])
@login_required
def manage_reports():
    form = ReportForm()
    org_id = current_user.org_id

    form.agent_id.choices = [(agent.id, agent.agentName) for agent in AgentService.get_all(org_id)]
    form.category_id.choices = [(category.id, category.categoryName) for category in CategoryService.get_all(org_id)]

    selected_date = request.args.get('date')  
    reports = ReportService.get_reports_by_date(org_id, selected_date)

    return render_template(Routes.REPORT, form=form, reports=reports)

@reportBlueprint.route('/delete_report/<int:report_id>', methods=['POST'])
@login_required
def delete_report(report_id):
    org_id = current_user.org_id
    report = ReportService.get_by_id(report_id, org_id)
    if report:
        # Reverse balance update
        total_kgs = (report.bags * 50) + report.kgs
        BalanceService.update_balance(org_id, report.category_id, report.price, total_kgs, 'SELL') # Reverse buy is like a sell
        ReportService.delete(report_id, org_id)
        flash("Report deleted successfully!", "success")
    else:
        flash("Report not found or access denied!", "danger")

    return redirect(url_for('report.manage_reports'))

@reportBlueprint.route('/generate', methods=['GET'])
@login_required
def generate_report():
    selected_date = request.args.get('date')
    if not selected_date:
        return jsonify({"error": "Date is required"}), 400 

    filepath = ReportService.generate_excel_report(current_user.org_id, selected_date)
    if not filepath:
        return jsonify({"error": "No reports found for the selected date"}), 404

    filename = f"Report_{selected_date}.xlsx"
    return send_file(filepath, as_attachment=True, download_name=filename, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@reportBlueprint.route('/graph', methods=['GET'])
@login_required
def report_graph():
    from_date = request.args.get('from_date')
    to_date = request.args.get('to_date')
    category_code = request.args.get('category', "ALL")

    if not from_date or not to_date:
        return jsonify({"error": "Invalid date range!"}), 400

    graph_data = ReportService.get_graph_data(current_user.org_id, from_date, to_date, category_code)
    
    if not graph_data:
        return jsonify({"error": "No data found for the selected range"}), 404

    return jsonify(graph_data)