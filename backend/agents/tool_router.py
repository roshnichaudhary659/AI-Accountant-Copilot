import re

TOOLS = {
    "suspicious_transactions": [
        "suspicious transactions",
        "show suspicious transactions",
        "flag suspicious transactions",
        "fraudulent transactions",
    ],

    "weekend_transactions": [
        "weekend transactions",
        "find weekend transactions",
        "show weekend transactions",
        "transactions on weekends",
    ],

    "missing_descriptions": [
        "missing descriptions",
        "find transactions with missing descriptions",
        "show missing descriptions",
        "transactions with missing descriptions",
    ],

    "risk_summary": [
        "risk summary",
        "generate risk summary",
        "financial risk",
        "risk report",
        "audit risk",
        "overall risk",
    ],

    "summary": [
        "summary",
        "summarize",
        "describe",
        "overview",
        "dataset",
        "file",
        "about dataset",
        "about file",
        "what is this dataset",
        "explain dataset",
        "tell me about the data",
    ],

    "monthly_revenue": [
        "show monthly revenue",
        "monthly revenue",
        "monthly sales",
        "monthly income",
        "revenue by month",
        "sales by month",
        "revenue trend",
        "sales trend",
        "plot monthly revenue",
        "visualize monthly revenue",
        "monthly revenue chart",
        "revenue chart",
    ],

    "total_revenue": [
        "revenue",
        "sales",
        "income",
        "turnover",
        "total revenue",
        "total sales",
        "sales amount",
        "money received",
        "money earned",
        "total amount earned",
        "business income",
    ],

    "monthly_expense": [
        "show monthly expenses",
        "monthly expense",
        "monthly expenses",
        "expense by month",
        "expenses by month",
        "expense trend",
        "plot monthly expenses",
        "visualize monthly expenses",
        "monthly expense chart",
    ],

    "total_expense": [
        "expense",
        "expenses",
        "cost",
        "costs",
        "spending",
        "total expense",
        "operating cost",
        "operating expenses",
        "money spent",
        "expenditure",
    ],

    "monthly_profit": [
        "show monthly profit",
        "monthly profit",
        "profit by month",
        "monthly profit chart",
        "profit trend",
        "plot monthly profit",
        "visualize monthly profit",
    ],

    "net_profit": [
        "profit",
        "net profit",
        "net income",
        "earnings",
        "profit earned",
        "overall profit",
        "bottom line",
    ],


    "revenue_forecast": [
        "forecast revenue",
        "revenue forecast",
        "predict revenue",
        "future revenue",
        "revenue prediction",
        "forecast sales",
        "sales forecast",
    ],

    "top_customers": [
        "top customer",
        "best customer",
        "highest customer",
        "largest customer",
        "customer revenue",
    ],

    "top_products": [
        "top product",
        "best product",
        "highest selling product",
        "best selling product",
        "top selling product",
    ],

    "duplicate_payments": [
        "duplicate payment",
        "duplicate payments",
        "duplicate transaction",
        "duplicate transactions",
    ],

    "duplicates": [
        "duplicate",
        "duplicates",
        "duplicate rows",
    ],

    "missing_values": [
        "missing",
        "null",
        "blank",
        "empty",
        "missing values",
    ],

    "fraud_score": [
        "fraud score",
        "fraud risk",
        "fraud",
        "risk score",
    ],

    "high_value_transactions": [
        "high value transaction",
        "high value transactions",
        "large transaction",
        "large transactions",
        "large payment",
        "high payment",
    ],

    "unusual_transactions": [
        "unusual transaction",
        "unusual transactions",
        "anomaly",
        "anomalies",
        "abnormal transaction",
        "outlier",
    ],

    "profit_loss": [
        "profit and loss",
        "profit & loss",
        "p&l",
        "income statement",
        "profit loss",
        "generate profit and loss",
    ],

    "trial_balance": [
        "trial balance",
        "generate trial balance",
        "show trial balance",
        "tb",
    ],

    "balance_sheet": [
        "balance sheet",
        "generate balance sheet",
        "show balance sheet",
        "statement of financial position",
    ],

    "cash_flow": [
        "cash flow",
        "cashflow",
        "cash flow statement",
        "generate cash flow",
        "show cash flow",
    ],

    "audit_summary": [
        "audit summary",
        "audit report",
        "audit findings",
    ],

    "kpis": [
        "kpi",
        "kpis",
        "financial kpi",
        "financial ratios",
    ],

    "variance": [
        "variance",
        "variance analysis",
    ],

    "cfo_report": [
        "cfo report",
        "generate cfo report",
        "executive report",
        "financial summary",
        "management report",
        "executive summary",
        "business summary",
        "company summary",
    ],

    "expense_forecast": [
        "forecast expense",
        "forecast expenses",
        "expense forecast",
        "expenses forecast",
        "predict expenses",
        "future expenses",
    ],

    "profit_forecast": [
        "forecast profit",
        "profit forecast",
        "predict profit",
        "future profit",
        "profit prediction",
    ],

    "cashflow_forecast": [
        "cash flow forecast",
        "cashflow forecast",
        "forecast cash flow",
        "predict cash flow",
        "future cash flow",
    ],
}

def detect_tool(question: str):
    q = question.lower().strip()

    matches = []

    for tool, keywords in TOOLS.items():
        for keyword in keywords:
            if re.search(rf"\b{re.escape(keyword.lower())}\b", q):
                matches.append((len(keyword), tool))

    if not matches:
        return None

    matches.sort(reverse=True)

    return matches[0][1]
