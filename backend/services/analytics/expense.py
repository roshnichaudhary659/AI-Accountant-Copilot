import pandas as pd

from services.analytics.helpers import (
    find_column,
    find_numeric_column,
    get_date_column,
    group_sum,
)

def total_expense(df):
    expense_col = find_numeric_column(
        df,
        [
            "expense",
            "expenses",
            "cost",
            "debit",
            "purchase",
            "payment",
        ],
    )

    if expense_col is None:
        return None

    expense = pd.to_numeric(
        df[expense_col],
        errors="coerce",
    ).fillna(0)

    return {
        "column": expense_col,
        "value": float(expense.sum()),
    }

def monthly_expense(df):
    expense = total_expense(df)

    if expense is None:
        return None

    expense_col = expense["column"]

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
        .groupby("Month")[expense_col]
        .sum()
        .reset_index()
    )

    return monthly.to_dict(orient="records")

def expense_by_department(df):
    expense = total_expense(df)

    if expense is None:
        return None

    expense_col = expense["column"]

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
        expense_col,
    )

    return result.to_dict(orient="records")

def expense_by_cost_center(df):
    expense = total_expense(df)

    if expense is None:
        return None

    expense_col = expense["column"]

    cost_col = find_column(
        df,
        [
            "costcenter",
            "cost_center",
            "cost centre",
            "cost center",
        ],
    )

    if cost_col is None:
        return None

    result = group_sum(
        df,
        cost_col,
        expense_col,
    )

    return result.to_dict(orient="records")

def get_date_column(df):
    for col in df.columns:
        name = str(col).lower()

        if any(word in name for word in [
            "date",
            "txn",
            "transaction",
            "invoice",
            "posting",
        ]):
            return col

    return None

def find_best_column(df, keywords):
    """
    Finds the best matching numeric column using keyword similarity.
    """

    numeric_cols = list(df.select_dtypes(include="number").columns)

    if not numeric_cols:
        return None

    # 1. Exact keyword match
    for col in numeric_cols:
        name = col.lower()

        if any(keyword in name for keyword in keywords):
            return col

    # 2. Generic accounting names
    generic = [
        "amount",
        "value",
        "total",
        "balance",
        "price",
        "payment",
        "transaction",
    ]

    for col in numeric_cols:
        name = col.lower()

        if any(word in name for word in generic):
            return col

    # 3. Fallback: largest numeric column
    return numeric_cols[0]


def find_column(df, keywords):
    """
    Find the first column containing one of the keywords.
    """

    for column in df.columns:
        name = str(column).lower()

        for keyword in keywords:
            if keyword in name:
                return column

    return None


def monthly_expense(df):
    expense = total_expense(df)

    if expense is None:
        return None

    expense_col = expense["column"]

    date_col = get_date_column(df)

    for col in df.columns:
        name = str(col).lower()

        if any(word in name for word in [
            "date",
            "txn",
            "transaction",
            "invoice",
            "posting",
        ]):
            date_col = col
            break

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
        .groupby("Month")[expense_col]
        .sum()
        .reset_index()
    )

    return monthly.to_dict(orient="records")


def total_expense(df):
    expense_col = find_best_column(
        df,
        [
            "expense",
            "expenses",
            "cost",
            "costs",
            "operating expense",
            "opex",
            "purchase",
            "spending",
        ],
    )

    if expense_col is None:
        return None

    expense = pd.to_numeric(
        df[expense_col],
        errors="coerce",
    ).fillna(0)

    return {
        "column": expense_col,
        "value": float(expense.sum()),
    }
