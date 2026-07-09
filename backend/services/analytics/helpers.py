import pandas as pd


def find_column(df, keywords):
    """
    Find the first column whose name contains any keyword.
    """

    for col in df.columns:
        name = str(col).lower()

        if any(keyword in name for keyword in keywords):
            return col

    return None


def find_numeric_column(df, keywords):
    """
    Find the best matching numeric column.
    """

    numeric = list(df.select_dtypes(include="number").columns)

    if not numeric:
        return None

    for col in numeric:
        name = col.lower()

        if any(keyword in name for keyword in keywords):
            return col

    return None


def group_sum(df, group_col, value_col):
    """
    Generic group-by sum helper.
    """

    result = (
        df.groupby(group_col)[value_col]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    return result


def get_date_column(df):
    return find_column(
        df,
        [
            "date",
            "txn",
            "transaction",
            "posting",
            "invoice",
        ],
    )
