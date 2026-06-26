from datetime import datetime
from io import BytesIO
import math
import warnings

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from services.accounting_analytics import build_accounting_analytics, find_column, money
from services.audit_service import build_audit_report


def safe_records(df: pd.DataFrame, limit=50):
    preview = df.head(limit).replace([np.inf, -np.inf], np.nan)
    return preview.astype(object).where(pd.notna(preview), None).to_dict(orient="records")


def date_column(df: pd.DataFrame):
    for column in df.columns:
        name = str(column).lower()
        if any(key in name for key in ["date", "month", "period", "posted"]):
            parsed = pd.to_datetime(df[column], errors="coerce")
            if parsed.notna().mean() >= 0.5:
                return column
    return None


def monthly_series(df: pd.DataFrame, value_col: str):
    dcol = date_column(df)
    if not dcol or not value_col:
        return pd.DataFrame(columns=["period", "amount"])

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        working = pd.DataFrame({
            "period": pd.to_datetime(df[dcol], errors="coerce"),
            "amount": pd.to_numeric(df[value_col], errors="coerce"),
        }).dropna()

    if working.empty:
        return pd.DataFrame(columns=["period", "amount"])

    working["period"] = working["period"].dt.to_period("M").dt.to_timestamp()
    return working.groupby("period", as_index=False)["amount"].sum().sort_values("period")


def build_tax_compliance(df: pd.DataFrame):
    analytics = build_accounting_analytics(df)
    raw = analytics.get("raw", {})
    tax_col = find_column(df, ["tax", "vat", "gst"], numeric_only=True)
    revenue_col = find_column(df, ["revenue", "sales", "income", "credit", "receipt"], numeric_only=True)
    expense_col = find_column(df, ["expense", "cost", "debit", "spend", "payment", "purchase"], numeric_only=True)

    revenue = raw.get("revenue", 0.0)
    expenses = raw.get("expenses", 0.0)
    profit = raw.get("profit", revenue - expenses)
    collected_tax = float(df[tax_col].sum()) if tax_col else revenue * 0.13
    input_credit = expenses * 0.13 if expense_col else 0.0
    liability = max(collected_tax - input_credit, 0.0)
    income_tax = max(profit, 0.0) * 0.25

    obligations = [
        {"obligation": "GST/VAT return", "status": "Ready" if revenue_col else "Needs revenue data", "due": "Monthly"},
        {"obligation": "Income tax estimate", "status": "Ready", "due": "Quarterly"},
        {"obligation": "TDS/WHT review", "status": "Review", "due": "Before payment run"},
        {"obligation": "Audit working papers", "status": "Ready" if len(df) else "No data", "due": "Year end"},
    ]

    return {
        "summary": {
            "taxable_sales": money(revenue),
            "input_tax_credit": money(input_credit),
            "gst_vat_liability": money(liability),
            "estimated_income_tax": money(income_tax),
            "effective_tax_rate": f"{(income_tax / profit * 100):.2f}%" if profit > 0 else "N/A",
        },
        "obligations": obligations,
        "recommendations": [
            "Reconcile tax ledgers against sales and purchase registers before filing.",
            "Review high-value expenses for supporting invoices and input credit eligibility.",
            "Keep audit trails for manual adjustments, journal entries, and tax overrides.",
        ],
    }


def build_forecasting(df: pd.DataFrame):
    revenue_col = find_column(df, ["revenue", "sales", "income", "credit", "receipt"], numeric_only=True)
    expense_col = find_column(df, ["expense", "cost", "debit", "spend", "payment", "purchase"], numeric_only=True)
    revenue = monthly_series(df, revenue_col)
    expenses = monthly_series(df, expense_col)

    if revenue.empty:
        numeric_cols = list(df.select_dtypes(include="number").columns)
        if numeric_cols:
            revenue_col = numeric_cols[0]
            revenue = pd.DataFrame({
                "period": pd.date_range(end=pd.Timestamp.today().normalize(), periods=min(len(df), 12), freq="MS"),
                "amount": pd.to_numeric(df[revenue_col].head(12), errors="coerce").fillna(0).values[:min(len(df), 12)],
            })

    base = revenue.tail(12).copy()
    if base.empty:
        return {
            "status": "unavailable",
            "forecast": [],
            "budget": [],
            "insights": ["Upload dated revenue and expense data to generate forecasts."],
        }

    growth = base["amount"].pct_change().replace([np.inf, -np.inf], np.nan).dropna()
    avg_growth = float(growth.tail(6).mean()) if not growth.empty and not math.isnan(float(growth.tail(6).mean())) else 0.02
    last_period = pd.to_datetime(base["period"].max())
    last_value = float(base["amount"].iloc[-1])

    forecast = []
    for step in range(1, 7):
        last_value = max(0.0, last_value * (1 + avg_growth))
        forecast.append({
            "period": (last_period + pd.DateOffset(months=step)).strftime("%Y-%m"),
            "forecast_revenue": round(last_value, 2),
            "scenario": "Base",
        })

    expense_total = float(expenses["amount"].tail(6).mean()) if not expenses.empty else last_value * 0.65
    budget = [
        {"category": "Revenue", "monthly_budget": round(last_value, 2), "owner": "Finance"},
        {"category": "Operating Expenses", "monthly_budget": round(expense_total, 2), "owner": "Operations"},
        {"category": "Tax Provision", "monthly_budget": round(max(last_value - expense_total, 0) * 0.25, 2), "owner": "Tax"},
        {"category": "Working Capital Reserve", "monthly_budget": round(last_value * 0.1, 2), "owner": "Treasury"},
    ]

    return {
        "status": "available",
        "forecast": forecast,
        "budget": budget,
        "insights": [
            f"Forecast uses an average monthly growth rate of {avg_growth * 100:.2f}%.",
            "Review forecast assumptions against seasonality, tax due dates, and receivable collection timing.",
        ],
    }


def build_clients(df: pd.DataFrame):
    customer_col = find_column(df, ["customer", "client", "buyer"])
    revenue_col = find_column(df, ["revenue", "sales", "income", "credit", "receipt"], numeric_only=True)
    receivable_col = find_column(df, ["receivable", "ar", "outstanding"], numeric_only=True)

    if not customer_col:
        return {
            "clients": [],
            "summary": {"active_clients": 0, "top_client": "N/A", "receivables": "N/A"},
        }

    value_col = revenue_col or receivable_col
    grouped = df.groupby(customer_col)[value_col].sum().sort_values(ascending=False) if value_col else df[customer_col].value_counts()
    clients = [
        {
            "client": str(client),
            "revenue_or_activity": money(float(value)),
            "status": "Priority" if rank < 3 else "Active",
            "next_action": "Review receivables" if receivable_col else "Schedule monthly close",
        }
        for rank, (client, value) in enumerate(grouped.head(25).items())
    ]

    return {
        "clients": clients,
        "summary": {
            "active_clients": int(df[customer_col].nunique()),
            "top_client": str(grouped.index[0]) if len(grouped) else "N/A",
            "receivables": money(float(df[receivable_col].sum())) if receivable_col else "Modeled",
        },
    }


def build_activity_log(df: pd.DataFrame, file_name: str):
    audit = build_audit_report(df)
    analytics = build_accounting_analytics(df)
    return [
        {"time": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "module": "Upload", "activity": f"Loaded {file_name or 'dataset'} with {len(df)} rows.", "status": "Complete"},
        {"time": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "module": "Analytics", "activity": f"Generated {len(analytics.get('kpis', {}))} KPI metrics.", "status": "Complete"},
        {"time": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "module": "Audit", "activity": f"Risk rating: {audit.get('overall_risk', 'N/A')}.", "status": "Review" if audit.get("overall_risk") != "Low" else "Complete"},
        {"time": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "module": "Compliance", "activity": "Prepared tax and compliance checklist.", "status": "Ready"},
    ]


def render_text_document(df: pd.DataFrame, document_type: str, analytics: dict, audit: dict, tax: dict):
    lines = [
        document_type,
        "=" * len(document_type),
        f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "Executive Summary",
        "-----------------",
    ]
    for key, value in analytics.get("kpis", {}).items():
        lines.append(f"{key}: {value}")
    lines += ["", "Audit Overview", "--------------", f"Overall Risk: {audit.get('overall_risk', 'N/A')}"]
    for finding in audit.get("findings", [])[:8]:
        lines.append(f"- {finding.get('severity')}: {finding.get('observation')}")
    lines += ["", "Tax Summary", "-----------"]
    for key, value in tax.get("summary", {}).items():
        lines.append(f"{key.replace('_', ' ').title()}: {value}")
    lines += ["", "Data Preview", "------------", df.head(10).to_string(index=False)]
    return "\n".join(lines)


def simple_pdf_bytes(title: str, body: str):
    text = (title + "\n\n" + body).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    lines = text.splitlines()[:45]
    stream_lines = ["BT", "/F1 12 Tf", "50 780 Td"]
    for idx, line in enumerate(lines):
        if idx:
            stream_lines.append("0 -16 Td")
        stream_lines.append(f"({line[:95]}) Tj")
    stream_lines.append("ET")
    stream = "\n".join(stream_lines).encode("latin-1", errors="replace")
    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj",
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
        b"5 0 obj << /Length " + str(len(stream)).encode() + b" >> stream\n" + stream + b"\nendstream endobj",
    ]
    pdf = [b"%PDF-1.4\n"]
    offsets = []
    for obj in objects:
        offsets.append(sum(len(part) for part in pdf))
        pdf.append(obj + b"\n")
    xref = sum(len(part) for part in pdf)
    pdf.append(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets:
        pdf.append(f"{offset:010d} 00000 n \n".encode())
    pdf.append(f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode())
    return b"".join(pdf)


def build_document(df: pd.DataFrame, document_type: str, fmt: str):
    analytics = build_accounting_analytics(df)
    audit = build_audit_report(df)
    tax = build_tax_compliance(df)
    body = render_text_document(df, document_type, analytics, audit, tax)

    if fmt == "pdf":
        return simple_pdf_bytes(document_type, body), "application/pdf", "pdf"
    if fmt == "word":
        html = f"<html><body><pre>{body}</pre></body></html>"
        return html.encode("utf-8"), "application/msword", "doc"
    if fmt == "excel":
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Document"
        sheet["A1"] = document_type
        sheet["A1"].font = Font(bold=True, size=14)
        sheet["A3"] = "KPI"
        sheet["B3"] = "Value"
        for cell in sheet[3]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="D9E1F2")
        for row, (key, value) in enumerate(analytics.get("kpis", {}).items(), start=4):
            sheet[f"A{row}"] = key
            sheet[f"B{row}"] = value
        buffer = BytesIO()
        workbook.save(buffer)
        buffer.seek(0)
        return buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xlsx"
    return body.encode("utf-8"), "text/plain", "txt"
