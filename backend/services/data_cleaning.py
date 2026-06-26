import math
import re
import warnings

import numpy as np
import pandas as pd


DATE_KEYWORDS = ["date", "posted", "period", "month", "year", "txn", "transaction"]
AMOUNT_KEYWORDS = ["amount", "revenue", "sales", "expense", "cost", "debit", "credit", "balance", "total", "payment"]
NEGATIVE_UNEXPECTED_KEYWORDS = ["revenue", "sales", "income", "credit", "deposit", "receipt"]


def normalize_name(column):
    return str(column).lower().replace("_", " ").replace("-", " ")


def find_columns(df, keywords):
    matches = []
    for column in df.columns:
        name = normalize_name(column)
        if any(keyword in name for keyword in keywords):
            matches.append(column)
    return matches


def is_date_like(series):
    if pd.api.types.is_datetime64_any_dtype(series):
        return True
    if pd.api.types.is_numeric_dtype(series):
        return False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        parsed = pd.to_datetime(series, errors="coerce")
    return parsed.notna().mean() >= 0.8


def detect_issues(df: pd.DataFrame):
    issues = []
    total_cells = max(len(df) * len(df.columns), 1)
    missing_count = int(df.isna().sum().sum())
    duplicate_count = int(df.duplicated().sum())

    if missing_count:
        issues.append({
            "category": "Missing Values",
            "severity": "Medium",
            "count": missing_count,
            "detail": f"{missing_count} null or missing values detected across the dataset.",
        })

    if duplicate_count:
        issues.append({
            "category": "Duplicate Rows",
            "severity": "High",
            "count": duplicate_count,
            "detail": f"{duplicate_count} duplicate rows detected — common in ledger exports.",
        })

    date_columns = [col for col in df.columns if is_date_like(df[col]) or any(k in normalize_name(col) for k in DATE_KEYWORDS)]
    for column in date_columns:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed = pd.to_datetime(df[column], errors="coerce")
        invalid_dates = int(parsed.isna().sum() - df[column].isna().sum())
        if invalid_dates > 0:
            issues.append({
                "category": "Invalid Dates",
                "severity": "Medium",
                "count": invalid_dates,
                "detail": f"{invalid_dates} invalid date values found in '{column}'.",
            })

    numeric_df = df.select_dtypes(include="number")
    for column in numeric_df.columns:
        series = numeric_df[column].dropna()
        if len(series) < 4 or series.std() == 0:
            continue
        z_scores = ((series - series.mean()) / series.std()).abs()
        outlier_count = int((z_scores > 3).sum())
        if outlier_count:
            issues.append({
                "category": "Outliers",
                "severity": "Medium",
                "count": outlier_count,
                "detail": f"{outlier_count} statistical outliers detected in '{column}'.",
            })

        if any(keyword in normalize_name(column) for keyword in NEGATIVE_UNEXPECTED_KEYWORDS):
            negative_count = int((series < 0).sum())
            if negative_count:
                issues.append({
                    "category": "Unexpected Negatives",
                    "severity": "High",
                    "count": negative_count,
                    "detail": f"{negative_count} negative values in '{column}' where positives are typically expected.",
                })

    for column in df.columns:
        if df[column].dtype == object:
            mixed_numeric = df[column].astype(str).str.match(r"^-?\d+(\.\d+)?$", na=False).sum()
            if 0 < mixed_numeric < len(df):
                issues.append({
                    "category": "Data Type Mismatch",
                    "severity": "Low",
                    "count": int(len(df) - mixed_numeric),
                    "detail": f"Column '{column}' mixes numeric and text formats.",
                })

    suspicious = find_columns(df, ["memo", "description", "narration", "vendor", "account"])
    if suspicious:
        text_col = suspicious[0]
        suspicious_patterns = df[text_col].astype(str).str.contains(
            r"(test|void|duplicate|round.?trip|suspicious|manual)",
            case=False,
            na=False,
        )
        suspicious_count = int(suspicious_patterns.sum())
        if suspicious_count:
            issues.append({
                "category": "Suspicious Entries",
                "severity": "High",
                "count": suspicious_count,
                "detail": f"{suspicious_count} entries in '{text_col}' match suspicious accounting keywords.",
            })

    completeness = max(0.0, 100.0 - (missing_count / total_cells * 100))
    duplicate_penalty = min(30.0, duplicate_count / max(len(df), 1) * 100)
    issue_penalty = min(25.0, len(issues) * 3)
    quality_score = max(0, min(100, round(completeness - duplicate_penalty - issue_penalty, 1)))

    missing_by_column = [
        {"column": str(column), "missing_values": int(value)}
        for column, value in df.isna().sum().sort_values(ascending=False).items()
        if int(value) > 0
    ]

    return {
        "statistics": {
            "total_rows": int(len(df)),
            "total_columns": int(len(df.columns)),
            "missing_values": missing_count,
            "duplicate_count": duplicate_count,
            "completeness_pct": round(completeness, 1),
            "quality_score": quality_score,
        },
        "issues": issues,
        "missing_by_column": missing_by_column[:15],
        "date_columns": date_columns,
        "numeric_columns": list(numeric_df.columns),
    }


def apply_cleaning(df: pd.DataFrame, actions: list[str]):
    cleaned = df.copy()
    applied = []

    if "remove_duplicates" in actions:
        before = len(cleaned)
        cleaned = cleaned.drop_duplicates()
        applied.append(f"Removed {before - len(cleaned)} duplicate rows")

    if "fill_missing" in actions:
        for column in cleaned.columns:
            if pd.api.types.is_numeric_dtype(cleaned[column]):
                cleaned[column] = cleaned[column].fillna(cleaned[column].median())
            else:
                cleaned[column] = cleaned[column].fillna("Unknown")
        applied.append("Filled missing values (median for numeric, 'Unknown' for text)")

    if "standardize_dates" in actions:
        for column in cleaned.columns:
            if is_date_like(cleaned[column]) or any(k in normalize_name(column) for k in DATE_KEYWORDS):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    cleaned[column] = pd.to_datetime(cleaned[column], errors="coerce")
                applied.append(f"Standardized dates in '{column}'")

    if "fix_formatting" in actions:
        for column in cleaned.select_dtypes(include="object").columns:
            cleaned[column] = (
                cleaned[column]
                .astype(str)
                .str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )
        applied.append("Trimmed whitespace and normalized text formatting")

    if "convert_types" in actions:
        for column in cleaned.columns:
            if cleaned[column].dtype == object:
                numeric = pd.to_numeric(cleaned[column], errors="coerce")
                if numeric.notna().mean() >= 0.8:
                    cleaned[column] = numeric
        applied.append("Converted columns with >80% numeric values to numbers")

    if "replace_inf" in actions or True:
        cleaned = cleaned.replace([np.inf, -np.inf], np.nan)
        if "replace_inf" in actions:
            applied.append("Replaced infinite values with null")

    if not applied:
        applied.append("No changes applied")

    profile = detect_issues(cleaned)
    return cleaned, applied, profile


def preview_records(df: pd.DataFrame, limit=50):
    preview_df = df.head(limit).replace([np.inf, -np.inf], np.nan)
    preview_df = preview_df.astype(object).where(pd.notna(preview_df), None)
    return preview_df.to_dict(orient="records")
