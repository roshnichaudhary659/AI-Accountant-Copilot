from services.analytics.expense import total_expense
from services.forecasting.engine import forecast_series


def expense_forecast(
    df,
    periods: int = 6,
):
    """
    Forecast future expenses using Prophet.
    """

    expense = total_expense(df)

    if expense is None:
        return None

    expense_column = expense["column"]

    return forecast_series(
        df=df,
        value_column=expense_column,
        periods=periods,
    )