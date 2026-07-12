import pandas as pd


def get_date_column(df):
    candidates = [
        "date",
        "transaction_date",
        "posting_date",
        "invoice_date",
        "entry_date",
        "datetime",
        "time",
    ]

    lower = {c.lower(): c for c in df.columns}

    for name in candidates:
        if name in lower:
            return lower[name]

    for col in df.columns:
        try:
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().mean() > 0.7:
                return col
        except Exception:
            continue

    return None