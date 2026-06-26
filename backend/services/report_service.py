from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows


def build_excel_report(df: pd.DataFrame, analytics: dict, audit: dict, report_type: str = "Financial Summary Report"):
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary["A1"] = report_type
    summary["A1"].font = Font(bold=True, size=14)
    summary["A3"] = "KPI"
    summary["B3"] = "Value"
    summary["A3"].font = Font(bold=True)
    summary["B3"].font = Font(bold=True)

    row = 4
    for label, value in analytics.get("kpis", {}).items():
        summary[f"A{row}"] = label
        summary[f"B{row}"] = value
        row += 1

    row += 1
    summary[f"A{row}"] = "AI Insights"
    summary[f"A{row}"].font = Font(bold=True)
    row += 1
    for insight in analytics.get("insights", []):
        summary[f"A{row}"] = insight
        row += 1

    audit_sheet = workbook.create_sheet("Audit Findings")
    audit_sheet.append(["Type", "Severity", "Count", "Observation", "Recommendation"])
    for cell in audit_sheet[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E1F2")
    for finding in audit.get("findings", []):
        audit_sheet.append([
            finding.get("type"),
            finding.get("severity"),
            finding.get("count"),
            finding.get("observation"),
            finding.get("recommendation"),
        ])

    data_sheet = workbook.create_sheet("Data")
    for row in dataframe_to_rows(df.head(5000), index=False, header=True):
        data_sheet.append(row)

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def build_csv_export(df: pd.DataFrame):
    return df.to_csv(index=False).encode("utf-8")
