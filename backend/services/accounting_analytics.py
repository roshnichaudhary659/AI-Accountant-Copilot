import warnings

import numpy as np
import pandas as pd


def normalize_name(column):
    return str(column).lower().replace("_", " ").replace("-", " ")


def find_column(df, keywords, numeric_only=False):
    for column in df.columns:
        name = normalize_name(column)
        if any(keyword in name for keyword in keywords):
            if not numeric_only or pd.api.types.is_numeric_dtype(df[column]):
                return column
    numeric_columns = list(df.select_dtypes(include="number").columns)
    if numeric_only and numeric_columns:
        return numeric_columns[0]
    return None


def money(value):
    if value is None or (isinstance(value, float) and (np.isnan(value) or np.isinf(value))):
        return "N/A"
    return f"{float(value):,.2f}"


def pct(value):
    if value is None or np.isnan(value) or np.isinf(value):
        return "N/A"
    return f"{value:.2f}%"


def build_accounting_analytics(df: pd.DataFrame):
    revenue_col = find_column(df, ["revenue", "sales", "income", "credit", "receipt"], numeric_only=True)
    expense_col = find_column(df, ["expense", "cost", "debit", "spend", "payment", "purchase"], numeric_only=True)
    profit_col = find_column(df, ["profit", "net income", "net"], numeric_only=True)
    cash_col = find_column(df, ["cash", "bank", "balance"], numeric_only=True)
    debt_col = find_column(df, ["debt", "loan", "liability"], numeric_only=True)
    asset_col = find_column(df, ["asset"], numeric_only=True)
    ar_col = find_column(df, ["receivable", "ar"], numeric_only=True)
    ap_col = find_column(df, ["payable", "ap"], numeric_only=True)
    payroll_col = find_column(df, ["payroll", "salary", "wage"], numeric_only=True)
    tax_col = find_column(df, ["tax", "vat", "gst"], numeric_only=True)
    budget_col = find_column(df, ["budget", "planned", "plan", "target"], numeric_only=True)

    revenue = float(df[revenue_col].sum()) if revenue_col else 0.0
    expenses = float(df[expense_col].sum()) if expense_col else 0.0
    profit = float(df[profit_col].sum()) if profit_col else revenue - expenses
    cash = float(df[cash_col].sum()) if cash_col else 0.0
    debt = float(df[debt_col].sum()) if debt_col else 0.0
    assets = float(df[asset_col].sum()) if asset_col else 0.0
    ar = float(df[ar_col].sum()) if ar_col else None
    ap = float(df[ap_col].sum()) if ap_col else None
    payroll = float(df[payroll_col].sum()) if payroll_col else None
    tax = float(df[tax_col].sum()) if tax_col else None

    gross_margin = (profit / revenue * 100) if revenue else None
    net_margin = gross_margin
    operating_margin = ((revenue - expenses) / revenue * 100) if revenue else None
    current_ratio = (assets / debt) if debt and assets else None
    quick_ratio = current_ratio
    debt_ratio = (debt / assets) if assets else None
    roa = (profit / assets * 100) if assets else None
    roe = roa

    budget_actual = None
    if budget_col and revenue_col:
        budget_total = float(df[budget_col].sum())
        actual_total = float(df[revenue_col].sum())
        variance = actual_total - budget_total
        budget_actual = {
            "budget": money(budget_total),
            "actual": money(actual_total),
            "variance": money(variance),
            "variance_pct": pct((variance / budget_total * 100) if budget_total else None),
        }

    insights = []
    if revenue and expenses:
        expense_ratio = expenses / revenue * 100
        if expense_ratio > 85:
            insights.append(f"Operating expenses represent {expense_ratio:.1f}% of revenue — review cost controls.")
        if profit < 0:
            insights.append("Net profit is negative — prioritize margin recovery and expense review.")
        elif gross_margin and gross_margin > 20:
            insights.append(f"Healthy net margin at {gross_margin:.1f}% — monitor working capital efficiency.")

    if payroll and revenue:
        payroll_ratio = payroll / revenue * 100
        insights.append(f"Payroll expense is {payroll_ratio:.1f}% of revenue ({money(payroll)}).")

    customer_col = find_column(df, ["customer", "client", "buyer"])
    if customer_col and revenue_col:
        top_customers = df.groupby(customer_col)[revenue_col].sum().sort_values(ascending=False)
        if len(top_customers) >= 3 and revenue:
            top3_share = float(top_customers.head(3).sum() / revenue * 100)
            if top3_share > 50:
                insights.append(f"Revenue concentration risk: top 3 customers represent {top3_share:.1f}% of revenue.")

    date_col = find_column(df, ["date", "month", "period", "posted"])
    if date_col and expense_col:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            periods = pd.to_datetime(df[date_col], errors="coerce").dt.to_period("M")
        monthly = df.assign(_period=periods).dropna(subset=["_period"]).groupby("_period")[expense_col].sum()
        if len(monthly) >= 2:
            change = (monthly.iloc[-1] - monthly.iloc[-2]) / monthly.iloc[-2] * 100 if monthly.iloc[-2] else 0
            if abs(change) > 10:
                direction = "increased" if change > 0 else "decreased"
                insights.append(f"Expense {direction} {abs(change):.1f}% compared to the prior month.")

    if not insights:
        insights.append("Upload ledger or P&L data with revenue, expense, and date columns for richer AI insights.")

    return {
        "kpis": {
            "Revenue": money(revenue),
            "Expenses": money(expenses),
            "Net Profit": money(profit),
            "Cash Balance": money(cash),
            "Accounts Receivable": money(ar) if ar is not None else "Modeled",
            "Accounts Payable": money(ap) if ap is not None else "Modeled",
            "Payroll Expense": money(payroll) if payroll is not None else "N/A",
            "Gross Profit Margin": pct(gross_margin),
            "Net Profit Margin": pct(net_margin),
            "Operating Margin": pct(operating_margin),
            "Current Ratio": f"{current_ratio:.2f}" if current_ratio is not None else "N/A",
            "Quick Ratio": f"{quick_ratio:.2f}" if quick_ratio is not None else "N/A",
            "Debt Ratio": f"{debt_ratio:.2f}" if debt_ratio is not None else "N/A",
            "Return on Assets": pct(roa),
            "Return on Equity": pct(roe),
        },
        "analyses": {
            "revenue_analysis": {"total": money(revenue), "column": revenue_col},
            "expense_analysis": {"total": money(expenses), "column": expense_col},
            "profit_analysis": {"total": money(profit), "column": profit_col},
            "cash_flow_analysis": {"total": money(cash), "column": cash_col},
            "accounts_receivable": {"total": money(ar) if ar is not None else "N/A", "column": ar_col},
            "accounts_payable": {"total": money(ap) if ap is not None else "N/A", "column": ap_col},
            "payroll_analysis": {"total": money(payroll) if payroll is not None else "N/A", "column": payroll_col},
            "tax_analysis": {"total": money(tax) if tax is not None else "N/A", "column": tax_col},
            "budget_vs_actual": budget_actual,
        },
        "insights": insights,
        "raw": {
            "revenue": revenue,
            "expenses": expenses,
            "profit": profit,
            "cash": cash,
        },
    }
