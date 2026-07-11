from services.analytics.profit import monthly_profit

def profit_chart(df):
    data = monthly_profit(df)

    if not data:
        return None

    return {
        "type": "line_chart",
        "x": "Month",
        "data": data,
    }