import pandas as pd

from services.analytics.revenue import (
    total_revenue,
    monthly_revenue,

)

from services.analytics.expense import (
    total_expense,
    monthly_expense,
)

def net_profit(df):
    revenue = total_revenue(df)
    expense = total_expense(df)

    if revenue is None or expense is None:
        return None

    revenue_value = revenue["value"]
    expense_value = expense["value"]
    profit = revenue_value - expense_value

    if revenue_value != 0:
        profit_margin = (profit / revenue_value) * 100
        expense_ratio = (expense_value / revenue_value) * 100
    else:
        profit_margin = 0
        expense_ratio = 0

    return {
        "Revenue": revenue_value,
        "Expense": expense_value,
        "Net Profit": profit,
        "Gross Margin (%)": round(profit_margin, 2),
        "Expense Ratio (%)": round(expense_ratio, 2),
        "Profit Status": (
            "Profit"
            if profit > 0
            else "Loss"
            if profit < 0
            else "Break-even"
        ),
    }


def monthly_profit(df):
    revenue = monthly_revenue(df)
    expense = monthly_expense(df)

    if revenue is None or expense is None:
        return None

    revenue_df = pd.DataFrame(revenue)
    expense_df = pd.DataFrame(expense)

    revenue_col = revenue_df.columns[1]
    expense_col = expense_df.columns[1]

    merged = revenue_df.merge(
        expense_df,
        on="Month",
        how="outer",
    ).fillna(0)

    merged.rename(
        columns={
            revenue_col: "Revenue",
            expense_col: "Expense",
        },
        inplace=True,
    )

    merged["Profit"] = merged["Revenue"] - merged["Expense"]

    return merged.to_dict(orient="records")