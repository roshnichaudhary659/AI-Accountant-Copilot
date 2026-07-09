from services.analytics.revenue import total_revenue
from services.analytics.expense import total_expense
from services.analytics.profit import net_profit


def financial_kpis(df):

    revenue = total_revenue(df)
    expense = total_expense(df)
    profit = net_profit(df)

    if revenue is None or expense is None or profit is None:
        return None

    revenue_value = revenue["value"]
    expense_value = expense["value"]
    profit_value = profit["profit"]

    profit_margin = (
        (profit_value / revenue_value) * 100
        if revenue_value else 0
    )

    expense_ratio = (
        (expense_value / revenue_value) * 100
        if revenue_value else 0
    )

    return {
        "Revenue": round(revenue_value, 2),
        "Expense": round(expense_value, 2),
        "Net Profit": round(profit_value, 2),
        "Profit Margin (%)": round(profit_margin, 2),
        "Expense Ratio (%)": round(expense_ratio, 2),
    }