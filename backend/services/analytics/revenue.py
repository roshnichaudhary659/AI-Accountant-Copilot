import pandas as pd

from services.analytics.helpers import (
    find_column,
    find_numeric_column,
    get_date_column,
    group_sum,
)

def total_revenue(df):
    revenue_col = find_numeric_column(
    df,
    [
        "revenue",
        "sales",
        "income",
        "turnover",
        "invoice",
        "billing",
        "credit",
    ],
)
    if revenue_col is None:
        return None

    revenue = pd.to_numeric(
        df[revenue_col],
        errors="coerce",
    ).fillna(0)

    return {
        "column": revenue_col,
        "value": float(revenue.sum()),
    }


def monthly_revenue(df):
    revenue = total_revenue(df)

    if revenue is None:
        return None

    revenue_col = revenue["column"]

    # Find date column
    date_col = get_date_column(df)

    if date_col is None:
        return None

    temp = df.copy()

    temp[date_col] = pd.to_datetime(
        temp[date_col],
        errors="coerce",
    )

    temp = temp.dropna(subset=[date_col])

    temp["Month"] = temp[date_col].dt.strftime("%b %Y")

    monthly = (
        temp
        .groupby("Month")[revenue_col]
        .sum()
        .reset_index()
    )

    return monthly.to_dict(orient="records")


def monthly_revenue_chart(df):
    data = monthly_revenue(df)

    if data is None:
        return None

    revenue_key = list(data[0].keys())[1]

    return {
        "type": "line_chart",
        "title": "Monthly Revenue Trend",
        "x": "Month",
        "y": revenue_key,
        "data": data,
    }

def revenue_by_department(df):
    revenue = total_revenue(df)

    if revenue is None:
        return None

    revenue_col = revenue["column"]

    dept_col = find_column(
        df,
        [
            "department",
            "dept",
            "division",
            "business unit",
        ],
    )
    if dept_col is None:
        return None

    result = group_sum(
        df,
        dept_col,
        revenue_col,
    )
    return result.to_dict(orient="records")

def revenue_by_customer(df):
    revenue = total_revenue(df)

    if revenue is None:
        return None

    revenue_col = revenue["column"]

    customer_col = find_column(
        df,
        [
            "customer",
            "client",
            "party",
            "vendor",
            "company",
            "name",
        ],
    )

    if customer_col is None:
        return None

    result = group_sum(
        df,
        customer_col,
        revenue_col,
    )

    return result.to_dict(orient="records")

def revenue_insights(df):
    revenue = total_revenue(df)

    if revenue is None:
        return None

    insights = {
        "total_revenue": revenue["value"],
        "revenue_column": revenue["column"],
    }

    monthly = monthly_revenue(df)

    if monthly:
        revenue_key = list(monthly[0].keys())[1]

        highest = max(monthly, key=lambda x: x[revenue_key])
        lowest = min(monthly, key=lambda x: x[revenue_key])

        insights["highest_month"] = highest
        insights["lowest_month"] = lowest

    departments = revenue_by_department(df)

    if departments:
        dept_key = departments[0].keys()

        insights["top_department"] = departments[0]

    customers = revenue_by_customer(df)

    if customers:
        insights["top_customer"] = customers[0]

    return insights
