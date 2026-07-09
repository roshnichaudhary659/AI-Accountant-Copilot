def detect_intent(question: str) -> str:
    q = question.lower().strip()

    intents = {
        "DATASET_SUMMARY": [
            "summary",
            "summarize",
            "describe",
            "overview",
            "about dataset",
            "about file",
            "what is this dataset",
            "describe dataset",
            "describe file",
        ],

        "TOTAL_REVENUE": [
            "revenue",
            "sales",
            "income",
            "total revenue",
        ],

        "TOTAL_EXPENSE": [
            "expense",
            "expenses",
            "cost",
            "costs",
        ],

        "NET_PROFIT": [
            "profit",
            "net profit",
        ],

        "TOP_CUSTOMERS": [
            "top customer",
            "highest customer",
            "best customer",
            "customer revenue",
        ],

        "TOP_PRODUCTS": [
            "top product",
            "best product",
            "highest selling product",
        ],

        "DUPLICATES": [
            "duplicate",
            "duplicates",
        ],

        "MISSING_VALUES": [
            "missing",
            "null",
            "empty",
        ],

        "FORECAST": [
            "forecast",
            "prediction",
            "predict",
        ],

        "PROFIT_LOSS": [
            "profit and loss",
            "profit & loss",
            "p&l",
            "income statement",
        ],

        "TRIAL_BALANCE": [
            "trial balance",
        ],

        "BALANCE_SHEET": [
            "balance sheet",
            "statement of financial position",
        ],

        "CASH_FLOW": [
            "cash flow",
            "cash flow statement",
            "cashflow",
        ],
        "AUDIT": [
            "audit",
            "audit dataset",
            "audit report",
            "audit this file",
        ],

        "SUSPICIOUS_TRANSACTIONS": [
            "suspicious transactions",
            "fraud",
            "anomalies",
            "unusual transactions",
        ],

        "WEEKEND_TRANSACTIONS": [
            "weekend transactions",
            "weekend posting",
        ],

        "MISSING_DESCRIPTIONS": [
            "missing descriptions",
            "missing narration",
            "blank descriptions",
        ],

        "KPIS": [
            "kpi",
            "kpis",
            "financial health",
            "financial performance",
            "key metrics",
            "performance metrics",
        ],

        "VARIANCE": [
            "variance",
            "budget",
            "budget vs actual",
            "actual vs budget",
            "compare budget",
        ],

        "CFO_REPORT": [
            "cfo report",
            "executive report",
            "management report",
            "financial report",
        ],
    }

    for intent, keywords in intents.items():
        if any(keyword in q for keyword in keywords):
            return intent

    return "GENERAL_CHAT"