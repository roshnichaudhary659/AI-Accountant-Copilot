from services.analytics.expense import monthly_expense

def expense_chart(df):
    data = monthly_expense(df)

    if not data:
        return None

    return {
        "type": "line_chart",
        "x": "Month",
        "data": data,
    }