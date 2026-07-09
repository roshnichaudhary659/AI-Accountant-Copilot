import pandas as pd


def normalize_name(column):
    return str(column).lower().replace("_", " ").replace("-", " ")


def find_column(df, keywords, numeric_only=False):
    numeric_columns = set(df.select_dtypes(include="number").columns)

    for column in df.columns:
        name = normalize_name(column)

        if any(keyword in name for keyword in keywords):
            if not numeric_only or column in numeric_columns:
                return column

    return None


def financial_columns(df):
    numeric_columns = list(df.select_dtypes(include="number").columns)

    revenue = find_column(
        df,
        ["revenue", "sales", "income", "credit", "receipt"],
        numeric_only=True,
    )

    expense = find_column(
        df,
        ["expense", "cost", "debit", "spend", "payment", "purchase"],
        numeric_only=True,
    )

    profit = find_column(
        df,
        ["profit", "margin", "net income", "net"],
        numeric_only=True,
    )

    cash = find_column(
        df,
        ["cash", "bank", "balance"],
        numeric_only=True,
    )

    debt = find_column(
        df,
        ["debt", "loan", "liability"],
        numeric_only=True,
    )

    asset = find_column(
        df,
        ["asset"],
        numeric_only=True,
    )

    if not revenue and numeric_columns:
        revenue = numeric_columns[0]

    if not expense and len(numeric_columns) >= 2:
        expense = numeric_columns[1]

    return {
        "revenue": revenue,
        "expense": expense,
        "profit": profit,
        "cash": cash,
        "debt": debt,
        "asset": asset,
    }


def dataset_summary(df, file_name):
    numeric = list(df.select_dtypes(include="number").columns)
    categorical = list(df.select_dtypes(exclude="number").columns)

    return {
        "file_name": file_name,
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "numeric_columns": numeric,
        "categorical_columns": categorical,
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
    }


def build_context(df):
    return {
        "rows": len(df),
        "columns": list(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
    }