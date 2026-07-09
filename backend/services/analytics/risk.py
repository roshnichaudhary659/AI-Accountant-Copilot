import pandas as pd

def fraud_score(df):
    return {
        "Fraud Score": "Low",
        "Risk Level": "Normal",
    }


def high_value_transactions(df):
    numeric = df.select_dtypes(include="number")

    if numeric.empty:
        return None

    amount_col = numeric.columns[0]

    threshold = numeric[amount_col].quantile(0.95)

    result = df[df[amount_col] >= threshold].copy()

    # Convert datetime columns to string
    for col in result.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns:
        result[col] = result[col].astype(str)

    return result.to_dict(orient="records")


def duplicate_payments(df):
    return df[df.duplicated()].to_dict(orient="records")


def unusual_transactions(df):
    numeric = df.select_dtypes(include="number")

    if numeric.empty:
        return None

    amount_col = numeric.columns[0]

    mean = numeric[amount_col].mean()
    std = numeric[amount_col].std()

    upper = mean + (3 * std)

    return df[df[amount_col] > upper].to_dict(orient="records")


def risk_summary(df):
    return {
        "Duplicate Transactions": int(df.duplicated().sum()),
        "Missing Values": int(df.isna().sum().sum()),
        "Risk": "Low",
    }