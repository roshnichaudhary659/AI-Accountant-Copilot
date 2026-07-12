import pandas as pd
from prophet import Prophet

from services.utils.column_detector import get_date_column


def forecast_series(
    df: pd.DataFrame,
    value_column: str,
    periods: int = 6,
):
    """
    Generic Prophet forecasting engine.

    Parameters
    ----------
    df : DataFrame
        Source dataframe.

    value_column : str
        Numeric column to forecast.

    periods : int
        Number of future months.

    Returns
    -------
    dict
        Chart-ready forecast.
    """

    date_column = get_date_column(df)

    if date_column is None:
        return None

    temp = df.copy()

    temp[date_column] = pd.to_datetime(
        temp[date_column],
        errors="coerce",
    )

    temp = temp.dropna(
        subset=[
            date_column,
            value_column,
        ]
    )

    if temp.empty:
        return None

    monthly = (
        temp
        .groupby(
            pd.Grouper(
                key=date_column,
                freq="MS",
            )
        )[value_column]
        .sum()
        .reset_index()
    )

    monthly.columns = [
        "ds",
        "y",
    ]

    if len(monthly) < 2:
        return None

    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=False,
        daily_seasonality=False,
    )

    model.fit(monthly)

    future = model.make_future_dataframe(
        periods=periods,
        freq="MS",
    )

    forecast = model.predict(future)

    history_end = monthly["ds"].max()

    output = []

    for _, row in forecast.iterrows():

        output.append(
            {
                "Month": row["ds"].strftime("%b %Y"),
                "Value": round(float(row["yhat"]), 2),
                "Forecast": row["ds"] > history_end,
            }
        )

    return {
        "type": "line_chart",
        "x": "Month",
        "data": output,
    }