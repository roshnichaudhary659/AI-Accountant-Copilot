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

    return {
        "revenue": revenue["value"],
        "expense": expense["value"],
        "profit": revenue["value"] - expense["value"],
    }


def monthly_profit(df):
    from services.analytics.revenue import monthly_revenue
    from services.analytics.expense import monthly_expense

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