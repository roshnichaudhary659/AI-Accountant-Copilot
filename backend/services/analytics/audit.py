import pandas as pd


def audit_summary(df):
    """
    Generate a professional audit summary suitable for accountants,
    auditors, CFOs and finance teams.
    """

    duplicate_glid = 0
    missing_description = 0
    missing_account = 0
    zero_transactions = 0
    future_transactions = 0

    # Duplicate GL IDs
    if "GLID" in df.columns:
        duplicate_glid = int(df["GLID"].duplicated().sum())

    # Missing descriptions
    if "Description" in df.columns:
        missing_description = int(
            df["Description"].isna().sum()
        )

    # Missing account numbers
    if "AccountNumber" in df.columns:
        missing_account = int(
            df["AccountNumber"].isna().sum()
        )

    # Zero-value entries
    if {"Debit", "Credit"}.issubset(df.columns):

        debit = pd.to_numeric(
            df["Debit"],
            errors="coerce",
        ).fillna(0)

        credit = pd.to_numeric(
            df["Credit"],
            errors="coerce",
        ).fillna(0)

        zero_transactions = int(
            ((debit == 0) & (credit == 0)).sum()
        )

    # Future dated transactions
    if "TxnDate" in df.columns:

        dates = pd.to_datetime(
            df["TxnDate"],
            errors="coerce",
        )

        future_transactions = int(
            (dates > pd.Timestamp.today()).sum()
        )

    total_issues = (
        duplicate_glid
        + missing_description
        + missing_account
        + zero_transactions
        + future_transactions
    )

    if total_issues == 0:
        risk = "Low"
        status = "Passed"
        recommendation = (
            "No significant audit exceptions detected. "
            "Continue routine reconciliation and periodic internal control reviews."
        )
    elif total_issues <= 10:
        risk = "Medium"
        status = "Review Required"
        recommendation = (
            "A small number of audit exceptions were detected. "
            "Review the flagged transactions before financial reporting."
        )
    else:
        risk = "High"
        status = "Attention Required"
        recommendation = (
            "Multiple audit exceptions detected. "
            "Perform detailed investigation and reconciliation before finalizing accounts."
        )

    return {
        "Overall Audit Status": status,
        "Overall Risk": risk,
        "Duplicate GLIDs": duplicate_glid,
        "Missing Descriptions": missing_description,
        "Missing Account Numbers": missing_account,
        "Zero Value Transactions": zero_transactions,
        "Future Transactions": future_transactions,
        "Recommendation": recommendation,
    }

def suspicious_transactions(df):
    """
    Detect unusually large transactions using the IQR method.
    """

    if not {"Debit", "Credit"}.issubset(df.columns):
        return []

    temp = df.copy()

    temp["Amount"] = (
        pd.to_numeric(temp["Debit"], errors="coerce").fillna(0)
        + pd.to_numeric(temp["Credit"], errors="coerce").fillna(0)
    )

    q1 = temp["Amount"].quantile(0.25)
    q3 = temp["Amount"].quantile(0.75)

    iqr = q3 - q1
    upper = q3 + (1.5 * iqr)

    suspicious = temp[temp["Amount"] > upper].copy()

    if "TxnDate" in suspicious.columns:
        suspicious["TxnDate"] = pd.to_datetime(
            suspicious["TxnDate"],
            errors="coerce",
        ).dt.strftime("%Y-%m-%d")

    columns = [
        c for c in [
            "GLID",
            "TxnDate",
            "AccountNumber",
            "AccountName",
            "Debit",
            "Credit",
            "Description",
            "Amount",
        ]
        if c in suspicious.columns
    ]

    return suspicious[columns].to_dict(orient="records")


def weekend_transactions(df):
    """
    Detect transactions posted on weekends.
    """

    if "TxnDate" not in df.columns:
        return []

    temp = df.copy()

    temp["TxnDate"] = pd.to_datetime(
        temp["TxnDate"],
        errors="coerce",
    )

    temp = temp.dropna(subset=["TxnDate"])

    weekend = temp[
        temp["TxnDate"].dt.dayofweek >= 5
    ].copy()

    if "TxnDate" in weekend.columns:
        weekend["TxnDate"] = weekend["TxnDate"].dt.strftime("%Y-%m-%d")

    columns = [
        c for c in [
            "GLID",
            "TxnDate",
            "AccountNumber",
            "AccountName",
            "Debit",
            "Credit",
            "Description",
        ]
        if c in weekend.columns
    ]

    return weekend[columns].to_dict(orient="records")

def missing_descriptions(df):
    """
    List transactions with missing descriptions.
    """

    if "Description" not in df.columns:
        return []

    missing = df[
        df["Description"].isna()
    ]

    return missing.to_dict(orient="records")

