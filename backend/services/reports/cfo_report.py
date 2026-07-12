from services.analytics.revenue import total_revenue
from services.analytics.expense import total_expense
from services.analytics.profit import net_profit


def generate_cfo_report(df):
    revenue = total_revenue(df)
    expense = total_expense(df)
    profit = net_profit(df)

    if revenue is None or expense is None or profit is None:
        return None

    return {
        "Total Revenue": round(profit["revenue"], 2),
        "Total Expense": round(profit["expense"], 2),
        "Net Profit": round(profit["profit"], 2),
        "Profit Margin (%)": round(profit["profit_margin"], 2),
        "Expense Ratio (%)": round(profit["expense_ratio"], 2),
        "Status": profit["status"],
    }