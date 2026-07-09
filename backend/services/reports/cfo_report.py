from services.analytics.revenue import total_revenue
from services.analytics.expense import total_expense
from services.analytics.profit import net_profit


def generate_cfo_report(df):
    revenue = total_revenue(df)
    expense = total_expense(df)
    profit = net_profit(df)

    if revenue is None or expense is None or profit is None:
        return None

    margin = 0
    if revenue["value"] != 0:
        margin = (profit["profit"] / revenue["value"]) * 100

    return {
        "Total Revenue": round(revenue["value"], 2),
        "Total Expense": round(expense["value"], 2),
        "Net Profit": round(profit["profit"], 2),
        "Profit Margin (%)": round(margin, 2),
    }