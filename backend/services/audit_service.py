import warnings

import numpy as np
import pandas as pd


def normalize_name(column):
    return str(column).lower().replace("_", " ").replace("-", " ")


def find_column(df, keywords, numeric_only=False):
    for column in df.columns:
        name = normalize_name(column)
        if any(keyword in name for keyword in keywords):
            if not numeric_only or pd.api.types.is_numeric_dtype(df[column]):
                return column
    return None


def is_date_like(series):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        parsed = pd.to_datetime(series, errors="coerce")
    return parsed.notna().mean() >= 0.8


def build_audit_report(df: pd.DataFrame):
    findings = []
    risk_indicators = []

    duplicate_count = int(df.duplicated().sum())
    if duplicate_count:
        findings.append({
            "type": "Duplicate Transactions",
            "severity": "High",
            "count": duplicate_count,
            "observation": f"{duplicate_count} duplicate rows detected in the dataset.",
            "recommendation": "Review and remove duplicates before posting to the general ledger.",
        })
        risk_indicators.append({"indicator": "Duplicate Transactions", "level": "High", "score": min(100, duplicate_count * 5)})

    missing_count = int(df.isna().sum().sum())
    if missing_count:
        findings.append({
            "type": "Missing Data",
            "severity": "Medium",
            "count": missing_count,
            "observation": f"{missing_count} missing values may affect reconciliation accuracy.",
            "recommendation": "Complete missing fields before audit sign-off.",
        })
        risk_indicators.append({"indicator": "Data Completeness", "level": "Medium", "score": min(80, missing_count)})

    date_col = find_column(df, ["date", "month", "period", "posted"])
    if date_col and is_date_like(df[date_col]):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            periods = pd.to_datetime(df[date_col], errors="coerce").dropna().dt.to_period("M")
        if not periods.empty:
            expected = pd.period_range(periods.min(), periods.max(), freq="M")
            missing_periods = sorted(set(expected) - set(periods))
            if missing_periods:
                findings.append({
                    "type": "Missing Transactions",
                    "severity": "High",
                    "count": len(missing_periods),
                    "observation": f"{len(missing_periods)} month(s) missing between {periods.min()} and {periods.max()}.",
                    "recommendation": "Investigate gaps in transaction posting for the affected periods.",
                })
                risk_indicators.append({"indicator": "Period Gaps", "level": "High", "score": len(missing_periods) * 10})

    numeric_df = df.select_dtypes(include="number")
    for column in numeric_df.columns:
        series = numeric_df[column].dropna()
        if len(series) < 4 or series.std() == 0:
            continue
        z_scores = ((series - series.mean()) / series.std()).abs()
        outlier_count = int((z_scores > 3).sum())
        if outlier_count:
            findings.append({
                "type": "Outlier Values",
                "severity": "Medium",
                "count": outlier_count,
                "observation": f"{outlier_count} unusual values in '{column}' exceed 3 standard deviations.",
                "recommendation": "Verify supporting documentation for outlier transactions.",
            })
            risk_indicators.append({"indicator": f"Outliers in {column}", "level": "Medium", "score": outlier_count * 8})

    debit_col = find_column(df, ["debit", "withdrawal", "payment"], numeric_only=True)
    credit_col = find_column(df, ["credit", "deposit", "receipt"], numeric_only=True)
    reconciliation = []
    if debit_col and credit_col:
        debit_total = float(df[debit_col].sum())
        credit_total = float(df[credit_col].sum())
        variance = debit_total - credit_total
        balanced = abs(variance) < 0.01
        reconciliation.append({
            "check": "Debit vs Credit Balance",
            "debit_total": debit_total,
            "credit_total": credit_total,
            "variance": variance,
            "status": "Balanced" if balanced else "Variance",
        })
        if not balanced:
            findings.append({
                "type": "Ledger Inconsistency",
                "severity": "High",
                "count": 1,
                "observation": f"Debit/credit variance of {variance:,.2f} detected.",
                "recommendation": "Run trial balance and reconcile before close.",
            })
            risk_indicators.append({"indicator": "Debit/Credit Imbalance", "level": "High", "score": 90})

    text_col = find_column(df, ["description", "memo", "narration", "vendor", "account"])
    if text_col:
        fraud_patterns = df[text_col].astype(str).str.contains(
            r"(round.?trip|split|manual|override|test|void|duplicate)",
            case=False,
            na=False,
        )
        fraud_count = int(fraud_patterns.sum())
        if fraud_count:
            findings.append({
                "type": "Potential Fraud Indicators",
                "severity": "High",
                "count": fraud_count,
                "observation": f"{fraud_count} entries contain suspicious keywords in '{text_col}'.",
                "recommendation": "Perform substantive testing on flagged transactions.",
            })
            risk_indicators.append({"indicator": "Suspicious Keywords", "level": "High", "score": min(100, fraud_count * 15)})

    if not findings:
        findings.append({
            "type": "Control Review",
            "severity": "Low",
            "count": 0,
            "observation": "No major automated audit flags detected.",
            "recommendation": "Continue periodic reconciliation and variance review.",
        })

    overall_risk = "Low"
    if any(item["level"] == "High" for item in risk_indicators):
        overall_risk = "High"
    elif risk_indicators:
        overall_risk = "Medium"

    duplicate_rows = df[df.duplicated(keep=False)].head(25)
    duplicate_preview = []
    if duplicate_count:
        duplicate_preview_df = duplicate_rows.replace([np.inf, -np.inf], np.nan)
        duplicate_preview = (
            duplicate_preview_df.astype(object)
            .where(pd.notna(duplicate_preview_df), None)
            .to_dict(orient="records")
        )

    return {
        "overall_risk": overall_risk,
        "findings": findings,
        "risk_indicators": risk_indicators,
        "reconciliation": reconciliation,
        "duplicate_sample": duplicate_preview,
    }
