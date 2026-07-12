from services.analytics.profit import net_profit


def financial_kpis(df):
    profit = net_profit(df)

    if profit is None:
        return None

    return {
        "Revenue": round(profit["revenue"], 2),
        "Expense": round(profit["expense"], 2),
        "Net Profit": round(profit["profit"], 2),
        "Profit Margin (%)": profit["profit_margin"],
        "Expense Ratio (%)": profit["expense_ratio"],
        "Profit Status": profit["status"],
    }