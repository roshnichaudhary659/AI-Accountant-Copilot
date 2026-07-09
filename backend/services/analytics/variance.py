import pandas as pd

from services.analytics.revenue import total_revenue
from services.analytics.expense import total_expense


def variance_analysis(df):
    """
    Simple Actual vs Budget analysis.
    Budget is assumed to be 90% of actual.
    """

    revenue = total_revenue(df)
    expense = total_expense(df)

    if revenue is None or expense is None:
        return None

    revenue_actual = revenue["value"]
    expense_actual = expense["value"]

    revenue_budget = revenue_actual * 0.90
    expense_budget = expense_actual * 0.90

    return {
        "Revenue": {
            "Budget": round(revenue_budget, 2),
            "Actual": round(revenue_actual, 2),
            "Variance": round(revenue_actual - revenue_budget, 2),
        },
        "Expense": {
            "Budget": round(expense_budget, 2),
            "Actual": round(expense_actual, 2),
            "Variance": round(expense_actual - expense_budget, 2),
        },
    }