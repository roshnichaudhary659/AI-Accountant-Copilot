from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import pandas as pd
import plotly.express as px
import warnings

from services.data_store import get_dataframe, get_file_id

router = APIRouter()


class AccountingRequest(BaseModel):
    file_id: str
    instruction: str


def find_column(df, keywords, numeric_only=False):
    candidates = []

    for column in df.columns:
        normalized = str(column).lower().replace("_", " ").replace("-", " ")
        if any(keyword in normalized for keyword in keywords):
            candidates.append(column)

    if numeric_only:
        numeric_columns = set(df.select_dtypes(include="number").columns)
        candidates = [column for column in candidates if column in numeric_columns]

    return candidates[0] if candidates else None


def find_group_column(df, instruction):
    categorical_columns = list(df.select_dtypes(include=["object", "category", "bool"]).columns)
    instruction_lower = instruction.lower()

    for column in categorical_columns:
        if str(column).lower() in instruction_lower:
            return column

    for keywords in [
        ["department", "dept"],
        ["category", "type", "class"],
        ["vendor", "supplier", "merchant"],
        ["customer", "client"],
        ["region", "country", "city", "location"],
        ["account", "ledger"],
        ["product", "item", "sku"]
    ]:
        column = find_column(df, keywords)
        if column:
            return column

    return categorical_columns[0] if categorical_columns else None


def find_date_column(df):
    date_column = find_column(df, ["date", "month", "period", "posted"])
    if date_column and is_date_like_series(df[date_column]):
        return date_column

    for column in df.columns:
        if is_date_like_series(df[column], require_non_numeric=True):
            return column

    return None


def is_date_like_series(series, require_non_numeric=False):
    if require_non_numeric and pd.api.types.is_numeric_dtype(series):
        return False

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        parsed = pd.to_datetime(series, errors="coerce")
    return parsed.notna().mean() >= 0.8


def accounting_columns(df):
    numeric_columns = list(df.select_dtypes(include="number").columns)
    revenue = find_column(df, ["revenue", "sales", "income", "credit", "receipt"], numeric_only=True)
    expense = find_column(df, ["expense", "cost", "debit", "spend", "payment", "purchase"], numeric_only=True)
    profit = find_column(df, ["profit", "margin", "net income", "net"], numeric_only=True)

    if not revenue and numeric_columns:
        revenue = numeric_columns[0]

    if not expense and len(numeric_columns) >= 2:
        expense = numeric_columns[1]

    return revenue, expense, profit


def currency(value):
    return f"{value:,.2f}"


def make_payload(title, narrative, metrics, table=None, fig=None):
    return {
        "type": "accounting",
        "title": title,
        "narrative": narrative,
        "metrics": metrics,
        "table": table or [],
        "figure": fig.to_json() if fig else None
    }


def find_text_column(df):
    for keywords in [
        ["description", "memo", "narration", "details"],
        ["vendor", "supplier", "merchant"],
        ["account", "ledger"],
        ["category", "type"]
    ]:
        column = find_column(df, keywords)
        if column:
            return column

    categorical_columns = list(df.select_dtypes(include=["object", "category", "bool"]).columns)
    return categorical_columns[0] if categorical_columns else None


def categorize_expense(text):
    value = str(text).lower()
    rules = {
        "Rent and Facilities": ["rent", "lease", "office", "facility"],
        "Payroll": ["salary", "payroll", "wage", "bonus"],
        "Travel": ["hotel", "flight", "travel", "taxi", "uber"],
        "Utilities": ["electric", "water", "internet", "phone", "utility"],
        "Marketing": ["ad", "marketing", "campaign", "promotion"],
        "Software": ["software", "saas", "subscription", "cloud"],
        "Professional Fees": ["legal", "audit", "consulting", "accounting"],
        "Bank Charges": ["bank", "fee", "interest", "charge"]
    }

    for category, keywords in rules.items():
        if any(keyword in value for keyword in keywords):
            return category

    return "Other"


def debit_credit_columns(df):
    debit = find_column(df, ["debit", "withdrawal", "payment"], numeric_only=True)
    credit = find_column(df, ["credit", "deposit", "receipt"], numeric_only=True)
    return debit, credit


@router.post("/accounting")
def accounting(req: AccountingRequest):
    df = get_dataframe()

    if df is None or get_file_id() != req.file_id:
        return JSONResponse(
            status_code=404,
            content={
                "type": "error",
                "result": "Uploaded file was not found. Please upload the CSV again."
            }
        )

    instruction = req.instruction.strip()
    instruction_lower = instruction.lower()
    revenue_col, expense_col, profit_col = accounting_columns(df)

    if not revenue_col and not expense_col and not profit_col:
        return JSONResponse(
            status_code=400,
            content={
                "type": "error",
                "result": "No numeric accounting columns were found."
            }
        )

    revenue_total = float(df[revenue_col].sum()) if revenue_col else 0.0
    expense_total = float(df[expense_col].sum()) if expense_col else 0.0
    profit_total = float(df[profit_col].sum()) if profit_col else revenue_total - expense_total
    margin = (profit_total / revenue_total * 100) if revenue_total else 0.0
    working_df = df.copy()
    calculated_profit_col = None

    if not profit_col and revenue_col and expense_col:
        calculated_profit_col = "calculated_profit"
        working_df[calculated_profit_col] = working_df[revenue_col] - working_df[expense_col]

    base_metrics = {
        "Revenue": currency(revenue_total),
        "Expenses": currency(expense_total),
        "Net Profit": currency(profit_total),
        "Margin %": f"{margin:.2f}%"
    }

    if "missing" in instruction_lower:
        date_col = find_date_column(df)
        if not date_col:
            missing = df.isna().sum().reset_index()
            missing.columns = ["column", "missing_values"]
            return make_payload(
                "Missing Entry Detection",
                "No date column was found, so missing values by column are shown instead.",
                base_metrics,
                missing.to_dict(orient="records")
            )
        periods = pd.to_datetime(df[date_col], errors="coerce").dropna().dt.to_period("M")
        expected = pd.period_range(periods.min(), periods.max(), freq="M") if not periods.empty else []
        missing_periods = sorted(set(expected) - set(periods))
        table = [{"missing_period": str(period)} for period in missing_periods]
        return make_payload(
            "Missing Entry Detection",
            f"Checked monthly continuity using {date_col}.",
            base_metrics,
            table
        )

    if "journal" in instruction_lower or "entry" in instruction_lower:
        table = []
        if revenue_col and revenue_total:
            table.extend([
                {"account": "Cash / Accounts Receivable", "debit": revenue_total, "credit": 0.0, "memo": f"Recognize {revenue_col}"},
                {"account": "Revenue", "debit": 0.0, "credit": revenue_total, "memo": f"Recognize {revenue_col}"}
            ])
        if expense_col and expense_total:
            table.extend([
                {"account": "Expense", "debit": expense_total, "credit": 0.0, "memo": f"Record {expense_col}"},
                {"account": "Cash / Accounts Payable", "debit": 0.0, "credit": expense_total, "memo": f"Record {expense_col}"}
            ])
        return make_payload(
            "Journal Entry Suggestions",
            "Prepared draft journal entries from detected revenue and expense columns. Review account mapping before posting.",
            base_metrics,
            table
        )

    if "duplicate" in instruction_lower:
        duplicate_rows = df[df.duplicated(keep=False)].head(50)
        return make_payload(
            "Duplicate Transaction Detection",
            f"Detected {int(df.duplicated().sum())} duplicate transaction rows.",
            base_metrics,
            duplicate_rows.to_dict(orient="records")
        )

    if "categor" in instruction_lower:
        text_col = find_text_column(df)
        if not text_col:
            return make_payload(
                "Expense Categorization",
                "No text-like description, vendor, or account column was found for categorization.",
                base_metrics
            )
        categorized = df[[text_col]].copy()
        categorized["suggested_category"] = categorized[text_col].apply(categorize_expense)
        summary = categorized["suggested_category"].value_counts().reset_index()
        summary.columns = ["suggested_category", "count"]
        fig = px.bar(summary, x="suggested_category", y="count", title="Suggested Expense Categories")
        return make_payload(
            "Expense Categorization",
            f"Classified transactions using keyword rules from {text_col}.",
            base_metrics,
            summary.to_dict(orient="records"),
            fig
        )

    if "reconcile" in instruction_lower or "reconciliation" in instruction_lower:
        debit_col, credit_col = debit_credit_columns(df)
        if not debit_col or not credit_col:
            table = [{"check": "Debit/Credit columns", "status": "Not found", "variance": None}]
        else:
            debit_total = float(df[debit_col].sum())
            credit_total = float(df[credit_col].sum())
            table = [{
                "check": f"{debit_col} vs {credit_col}",
                "status": "Balanced" if round(debit_total - credit_total, 2) == 0 else "Variance",
                "debit_total": debit_total,
                "credit_total": credit_total,
                "variance": debit_total - credit_total
            }]
        return make_payload(
            "Reconciliation Assistance",
            "Compared available debit and credit fields and highlighted variance status.",
            base_metrics,
            table
        )

    if "income statement" in instruction_lower or "p&l" in instruction_lower or "profit and loss" in instruction_lower:
        table = [
            {"line_item": "Revenue", "amount": revenue_total},
            {"line_item": "Expenses", "amount": expense_total},
            {"line_item": "Net Profit", "amount": profit_total},
            {"line_item": "Margin %", "amount": margin}
        ]
        fig = px.bar(pd.DataFrame(table[:3]), x="line_item", y="amount", title="Income Statement")
        return make_payload(
            "Income Statement",
            "Generated a compact income statement from the detected accounting columns.",
            base_metrics,
            table,
            fig
        )

    if "trend" in instruction_lower or "monthly" in instruction_lower or "by month" in instruction_lower:
        date_col = find_date_column(df)
        if not date_col:
            return make_payload(
                "Accounting Summary",
                "I could not find a usable date column, so I returned the overall accounting totals.",
                base_metrics
            )

        trend_df = working_df.copy()
        trend_df[date_col] = pd.to_datetime(trend_df[date_col], errors="coerce")
        trend_df = trend_df.dropna(subset=[date_col])
        trend_df["period"] = trend_df[date_col].dt.to_period("M").astype(str)
        if "profit" in instruction_lower:
            value_col = profit_col or calculated_profit_col or revenue_col or expense_col
        elif "expense" in instruction_lower or "cost" in instruction_lower:
            value_col = expense_col or revenue_col or profit_col or calculated_profit_col
        else:
            value_col = revenue_col or profit_col or calculated_profit_col or expense_col
        grouped = trend_df.groupby("period", as_index=False)[value_col].sum()
        fig = px.line(grouped, x="period", y=value_col, markers=True, title=f"Monthly {value_col} Trend")
        return make_payload(
            f"Monthly {value_col} Trend",
            f"Grouped {value_col} by month using {date_col}.",
            base_metrics,
            grouped.to_dict(orient="records"),
            fig
        )

    if "by" in instruction_lower or "top" in instruction_lower or "breakdown" in instruction_lower:
        group_col = find_group_column(df, instruction)
        if "profit" in instruction_lower:
            value_col = profit_col or calculated_profit_col or revenue_col or expense_col
        elif "expense" in instruction_lower or "cost" in instruction_lower:
            value_col = expense_col or revenue_col or profit_col or calculated_profit_col
        else:
            value_col = revenue_col or profit_col or calculated_profit_col or expense_col

        if group_col and value_col:
            grouped = (
                working_df.groupby(group_col, dropna=False, as_index=False)[value_col]
                .sum()
                .sort_values(value_col, ascending=False)
                .head(15)
            )
            fig = px.bar(grouped, x=group_col, y=value_col, title=f"{value_col} by {group_col}")
            return make_payload(
                f"{value_col} by {group_col}",
                f"Calculated a grouped accounting breakdown using {group_col}.",
                base_metrics,
                grouped.to_dict(orient="records"),
                fig
            )

    return make_payload(
        "Accounting Summary",
        "Calculated accounting totals from the detected revenue, expense, and profit columns.",
        base_metrics
    )
