from services.analytics.revenue import total_revenue
from services.forecasting.engine import forecast_series


def revenue_forecast(
    df,
    periods: int = 6,
):
    """
    Forecast future revenue using Prophet.
    """

    revenue = total_revenue(df)

    if revenue is None:
        return None

    revenue_column = revenue["column"]

    return forecast_series(
        df=df,
        value_column=revenue_column,
        periods=periods,
    )