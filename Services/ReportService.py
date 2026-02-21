import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from Domain import db, Report, Category, Agent
from .BaseService import BaseService

class ReportService(BaseService):
    model = Report

    @classmethod
    def get_reports_by_date(cls, org_id, selected_date=None):
        query = Report.query.filter_by(org_id=org_id)
        if selected_date:
            query = query.filter(db.func.date(Report.date) == selected_date)
        return query.all()

    @classmethod
    def generate_excel_report(cls, org_id, selected_date):
        reports = db.session.query(Report, Category, Agent)\
            .join(Category).join(Agent)\
            .filter(Report.org_id == org_id, db.func.date(Report.date) == selected_date).all()

        if not reports:
            return None

        report_data_category = []
        report_data_agent = []
        
        for report, category, agent in reports:
            total_kgs = (report.bags * 50) + report.kgs
            total_price = (total_kgs * report.price) / 100

            report_data_category.append({
                "Category": category.categoryName,
                "Price": report.price,
                "Bags": report.bags,
                "Kgs": report.kgs,
                "Total Kgs": total_kgs,
                "Total Price": round(total_price, 2)
            })

            report_data_agent.append({
                "Agent": agent.agentName,
                "Category": category.categoryName,
                "Price": report.price,
                "Bags": report.bags,
                "Kgs": report.kgs,
                "Total Kgs": total_kgs,
                "Total Price": round(total_price, 2)
            })

        df_category = pd.DataFrame(report_data_category)
        if not df_category.empty:
            df_category.sort_values(by=["Category"], inplace=True)

        df_agent = pd.DataFrame(report_data_agent)
        if not df_agent.empty:
            df_agent.sort_values(by=["Agent"], inplace=True)

        wb = Workbook()
        ws_category = wb.active
        ws_category.title = "Category Report"
        ws_agent = wb.create_sheet(title="Agent Report")

        date_fill = PatternFill(start_color="BDD7EE", end_color="BDD7EE", fill_type="solid")
        olive_green_fill = PatternFill(start_color="C5E0B4", end_color="C5E0B4", fill_type="solid")
        bold_font = Font(bold=True)
        date_font = Font(bold=True, size=20)

        # Style Category Report
        ws_category.merge_cells("A1:E1")
        ws_category["A1"] = f"Date: {selected_date}"
        ws_category["A1"].font = date_font
        ws_category["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws_category["A1"].fill = date_fill

        row_num = 3
        if not df_category.empty:
            grouped_category = df_category.groupby("Category")
            for category, group in grouped_category:
                ws_category.merge_cells(f"A{row_num}:E{row_num}")
                ws_category[f"A{row_num}"] = category
                ws_category[f"A{row_num}"].font = bold_font
                ws_category[f"A{row_num}"].alignment = Alignment(horizontal="center", vertical="center")
                ws_category[f"A{row_num}"].fill = olive_green_fill
                row_num += 1

                headers = ["Price", "Bags", "Kgs", "Total Kgs", "Total Price"]
                ws_category.append(headers)
                for col in range(1, 6):
                    ws_category[get_column_letter(col) + str(row_num)].font = bold_font
                row_num += 1

                total_kgs_cat = 0
                total_price_cat = 0

                for _, row in group.iterrows():
                    ws_category.append([row["Price"], row["Bags"], row["Kgs"], row["Total Kgs"], round(row["Total Price"], 2)])
                    total_kgs_cat += row["Total Kgs"]
                    total_price_cat += row["Total Price"]
                    row_num += 1

                avg_price = round(total_price_cat / total_kgs_cat, 4) if total_kgs_cat > 0 else 0

                ws_category.append(["Total", "", "", total_kgs_cat, total_price_cat])
                for col in range(1, 6):
                    ws_category[get_column_letter(col) + str(row_num)].font = bold_font
                row_num += 1

                ws_category.append(["Average", "", "", "", round(avg_price, 2)])
                for col in range(1, 6):
                    ws_category[get_column_letter(col) + str(row_num)].font = bold_font
                row_num += 2

        # Style Agent Report
        ws_agent.merge_cells("A1:F1")
        ws_agent["A1"] = f"Date: {selected_date}"
        ws_agent["A1"].font = date_font
        ws_agent["A1"].alignment = Alignment(horizontal="center", vertical="center")
        ws_agent["A1"].fill = date_fill

        row_num = 3
        if not df_agent.empty:
            grouped_agent = df_agent.groupby("Agent")
            for agent, group in grouped_agent:
                ws_agent.merge_cells(f"A{row_num}:F{row_num}")
                ws_agent[f"A{row_num}"] = agent
                ws_agent[f"A{row_num}"].font = bold_font
                ws_agent[f"A{row_num}"].alignment = Alignment(horizontal="center", vertical="center")
                ws_agent[f"A{row_num}"].fill = olive_green_fill
                row_num += 1

                headers = ["Category", "Price", "Bags", "Kgs", "Total Kgs", "Total Price"]
                ws_agent.append(headers)
                for col in range(1, 7):
                    ws_agent[get_column_letter(col) + str(row_num)].font = bold_font
                row_num += 1

                for _, row in group.iterrows():
                    ws_agent.append([row["Category"], row["Price"], row["Bags"], row["Kgs"], row["Total Kgs"], round(row["Total Price"], 2)])
                    row_num += 1

                total_kgs_agent = group["Total Kgs"].sum()
                total_price_agent = group["Total Price"].sum()
                ws_agent.append(["Total", "", "", "", total_kgs_agent, total_price_agent])
                for col in range(1, 7):
                    ws_agent[get_column_letter(col) + str(row_num)].font = bold_font
                row_num += 2

        reports_dir = os.path.join(os.getcwd(), "static", "reports")
        os.makedirs(reports_dir, exist_ok=True)
        filename = f"Report_{selected_date}_{org_id}.xlsx"
        filepath = os.path.join(reports_dir, filename)
        wb.save(filepath)
        return filepath

    @classmethod
    def get_graph_data(cls, org_id, from_date, to_date, category_code="ALL"):
        total_kgs_expr = (Report.bags * 50) + Report.kgs
        total_price_expr = (total_kgs_expr * Report.price) / 100

        query = db.session.query(
            db.func.date(Report.date).label("date"),
            Category.categoryCode,
            Category.categoryName,
            (db.func.sum(total_price_expr) / db.func.nullif(db.func.sum(total_kgs_expr), 0)).label("avg_price")
        ).join(Category).filter(
            Report.org_id == org_id,
            db.func.date(Report.date) >= from_date,
            db.func.date(Report.date) <= to_date
        )

        if category_code != "ALL":
            query = query.filter(Category.categoryCode == category_code)

        results = query.group_by(Report.date, Category.categoryCode, Category.categoryName).all()
        
        if not results:
            return None

        df = pd.DataFrame(results, columns=["Date", "Category Code", "Category Name", "Avg Price"])
        
        traces = []
        for cat_code in df["Category Code"].unique():
            category_data = df[df["Category Code"] == cat_code]
            category_name = category_data["Category Name"].iloc[0]  
            traces.append({
                "x": category_data["Date"].astype(str).tolist(), 
                "y": category_data["Avg Price"].round(2).tolist(), 
                "mode": "lines+markers",
                "name": category_name  
            })
        
        return {
            "data": traces,
            "layout": {
                "xaxis": {"title": "Date"},
                "yaxis": {"title": "Average Price"},
                "showlegend": True  
            }
        }
