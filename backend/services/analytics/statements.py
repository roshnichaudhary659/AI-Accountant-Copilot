import pandas as pd

from services.analytics.revenue import total_revenue
from services.analytics.expense import total_expense

def profit_loss_statement(df):
    """
    Generate a basic Profit & Loss Statement.
    """

    revenue = total_revenue(df)
    expense = total_expense(df)

    if revenue is None or expense is None:
        return None

    net_profit = revenue["value"] - expense["value"]

    return {
        "Revenue": {
            revenue["column"]: revenue["value"],
        },

        "Expenses": {
            expense["column"]: expense["value"],
        },

        "Net Profit": net_profit,
    }

def trial_balance(df):
    """
    Generate Trial Balance from Debit/Credit columns.
    """

    account_col = None

    for col in df.columns:
        name = col.lower()

        if any(word in name for word in [
            "account",
            "accountname",
            "ledger",
            "gl",
        ]):
            account_col = col
            break

    if account_col is None:
        return None

    debit_col = None
    credit_col = None

    for col in df.columns:
        name = col.lower()

        if "debit" in name:
            debit_col = col

        if "credit" in name:
            credit_col = col

    if debit_col is None or credit_col is None:
        return None

    temp = df.copy()

    temp[debit_col] = pd.to_numeric(
        temp[debit_col],
        errors="coerce",
    ).fillna(0)

    temp[credit_col] = pd.to_numeric(
        temp[credit_col],
        errors="coerce",
    ).fillna(0)

    tb = (
        temp.groupby(account_col)[[debit_col, credit_col]]
        .sum()
        .reset_index()
    )

    return tb.to_dict(orient="records")

def balance_sheet(df):
    account_col = next((c for c in df.columns if "account" in c.lower()), None)
    debit_col = next((c for c in df.columns if "debit" in c.lower()), None)
    credit_col = next((c for c in df.columns if "credit" in c.lower()), None)

    if not all([account_col, debit_col, credit_col]):
        return None

    temp = df.copy()

    temp[debit_col] = pd.to_numeric(temp[debit_col], errors="coerce").fillna(0)
    temp[credit_col] = pd.to_numeric(temp[credit_col], errors="coerce").fillna(0)

    rows = []

    for _, row in temp.iterrows():

        account = str(row[account_col])
        debit = float(row[debit_col])
        credit = float(row[credit_col])

        lower = account.lower()

        if any(x in lower for x in ["cash", "bank", "asset", "inventory", "receivable"]):
            category = "Asset"

        elif any(x in lower for x in ["loan", "payable", "liability"]):
            category = "Liability"

        else:
            category = "Equity"

        rows.append({
            "Category": category,
            "Account": account,
            "Debit": debit,
            "Credit": credit,
        })

    return rows

def cash_flow_statement(df):
    account_col = next((c for c in df.columns if "account" in c.lower()), None)
    debit_col = next((c for c in df.columns if "debit" in c.lower()), None)
    credit_col = next((c for c in df.columns if "credit" in c.lower()), None)

    if not all([account_col, debit_col, credit_col]):
        return None

    temp = df.copy()

    temp[debit_col] = pd.to_numeric(temp[debit_col], errors="coerce").fillna(0)
    temp[credit_col] = pd.to_numeric(temp[credit_col], errors="coerce").fillna(0)

    operating = 0
    investing = 0
    financing = 0

    for _, row in temp.iterrows():

        account = str(row[account_col]).lower()

        amount = float(row[credit_col]) - float(row[debit_col])

        if any(x in account for x in ["sales", "revenue", "expense", "cash"]):
            operating += amount

        elif any(x in account for x in ["equipment", "asset", "building", "vehicle"]):
            investing += amount

        else:
            financing += amount

    return [
        {
            "Activity": "Operating",
            "Amount": round(operating, 2),
        },
        {
            "Activity": "Investing",
            "Amount": round(investing, 2),
        },
        {
            "Activity": "Financing",
            "Amount": round(financing, 2),
        },
        {
            "Activity": "Net Cash Flow",
            "Amount": round(operating + investing + financing, 2),
        },
    ]