from services.analytics.revenue import (
    total_revenue,
    monthly_revenue,
)

from services.analytics.expense import (
    total_expense,
    monthly_expense,
)

from services.analytics.profit import (
    net_profit,
    monthly_profit,
)

from services.analytics.statements import (
    profit_loss_statement,
    trial_balance,
    balance_sheet,
    cash_flow_statement,
)

from services.analytics.audit import (
    audit_summary,
    suspicious_transactions,
    weekend_transactions,
    missing_descriptions,
)

from services.analytics.kpi import financial_kpis
from services.analytics.variance import variance_analysis

from services.analytics.risk import (
    fraud_score,
    high_value_transactions,
    duplicate_payments,
    unusual_transactions,
    risk_summary,
)

from services.reports.cfo_report import generate_cfo_report


CALCULATORS = {
    # Revenue
    "total_revenue": total_revenue,
    "monthly_revenue": monthly_revenue,

    # Expense
    "total_expense": total_expense,
    "monthly_expense": monthly_expense,

    # Profit
    "net_profit": net_profit,
    "monthly_profit": monthly_profit,

    # Financial Statements
    "profit_loss": profit_loss_statement,
    "trial_balance": trial_balance,
    "balance_sheet": balance_sheet,
    "cash_flow": cash_flow_statement,

    # Audit
    "audit_summary": audit_summary,
    "suspicious_transactions": suspicious_transactions,
    "weekend_transactions": weekend_transactions,
    "missing_descriptions": missing_descriptions,

    # KPIs
    "kpis": financial_kpis,
    "variance": variance_analysis,

    # Risk
    "fraud_score": fraud_score,
    "high_value_transactions": high_value_transactions,
    "duplicate_payments": duplicate_payments,
    "unusual_transactions": unusual_transactions,
    "risk_summary": risk_summary,

    # Reports
    "cfo_report": generate_cfo_report,
}


def run_calculation(name: str, df):
    print("Finance Engine received:", name)

    calculator = CALCULATORS.get(name)

    if calculator is None:
        print("Calculator not found")
        return None

    result = calculator(df)

    print("Returned:")
    print(result)

    return result