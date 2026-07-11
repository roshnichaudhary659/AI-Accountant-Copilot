from services.analytics.revenue import monthly_revenue

def revenue_chart(df):
    data = monthly_revenue(df)

    if not data:
        return None

    return {
        "type": "line_chart",
        "x": "Month",
        "data": data,
    }