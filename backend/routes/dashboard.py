from fastapi import APIRouter
from fastapi.responses import JSONResponse
import math
import pandas as pd
import plotly.express as px
import warnings
import numpy as np

from services.data_store import get_dataframe, get_file_id, get_file_name

router = APIRouter()


def sanitize_for_json(value):
    if isinstance(value, dict):
        return {str(key): sanitize_for_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [sanitize_for_json(item) for item in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        if math.isnan(value) or math.isinf(value):
            return None
        return float(value)
    if value is pd.NA:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    return value


def json_safe_preview(df, limit=50):
    preview_df = df.head(limit).replace([np.inf, -np.inf], np.nan)
    return preview_df.where(pd.notna(preview_df), None).to_dict(orient="records")


def chart_payload(title, fig):
    return {
        "title": title,
        "figure": fig.to_json(),
    }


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


def safe_series(df, column):
    if not column or column not in df.columns:
        return None

    value = df[column]
    if isinstance(value, pd.DataFrame):
        return value.iloc[:, 0]

    return value


def find_date_column(df):
    preferred = find_column(df, ["date", "month", "period", "posted"])
    if preferred and is_date_like_series(df, preferred):
        return preferred

    for column in df.columns:
        if is_date_like_series(df, column, require_non_numeric=True):
            return column

    return None


def is_date_like_series(df, column, require_non_numeric=False):
    series = safe_series(df, column)
    if series is None:
        return False

    if require_non_numeric and pd.api.types.is_numeric_dtype(series):
        return False

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        parsed = pd.to_datetime(series, errors="coerce")
    return parsed.notna().mean() >= 0.8


def financial_columns(df):
    numeric_columns = list(df.select_dtypes(include="number").columns)
    revenue = find_column(df, ["revenue", "sales", "income", "credit", "receipt"], numeric_only=True)
    expense = find_column(df, ["expense", "cost", "debit", "spend", "payment", "purchase"], numeric_only=True)
    profit = find_column(df, ["profit", "margin", "net income", "net"], numeric_only=True)
    cash = find_column(df, ["cash", "bank", "balance"], numeric_only=True)
    debt = find_column(df, ["debt", "loan", "liability"], numeric_only=True)
    asset = find_column(df, ["asset"], numeric_only=True)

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
        "asset": asset
    }


def money(value):
    if value is None:
        return "N/A"
    try:
        if pd.isna(value) or math.isinf(float(value)):
            return "N/A"
    except (TypeError, ValueError):
        return "N/A"
    return f"{float(value):,.2f}"


def build_financial_profile(df):
    cols = financial_columns(df)
    revenue_series = safe_series(df, cols["revenue"])
    expense_series = safe_series(df, cols["expense"])
    profit_series = safe_series(df, cols["profit"])
    cash_series = safe_series(df, cols["cash"])
    debt_series = safe_series(df, cols["debt"])
    asset_series = safe_series(df, cols["asset"])

    revenue_total = float(revenue_series.sum()) if revenue_series is not None else 0.0
    expense_total = float(expense_series.sum()) if expense_series is not None else 0.0
    profit_total = float(profit_series.sum()) if profit_series is not None else revenue_total - expense_total
    cash_total = float(cash_series.sum()) if cash_series is not None else 0.0
    debt_total = float(debt_series.sum()) if debt_series is not None else 0.0
    asset_total = float(asset_series.sum()) if asset_series is not None else 0.0

    margin = (profit_total / revenue_total * 100) if revenue_total else 0.0
    expense_ratio = (expense_total / revenue_total * 100) if revenue_total else 0.0
    current_ratio = (asset_total / debt_total) if debt_total and asset_total else None
    dscr = (profit_total / debt_total) if debt_total else None

    health_score = 50
    if margin > 20:
        health_score += 20
    elif margin < 5:
        health_score -= 15
    if expense_ratio < 70:
        health_score += 10
    elif expense_ratio > 95:
        health_score -= 15
    if debt_total and profit_total > debt_total * 0.25:
        health_score += 10
    elif debt_total and profit_total <= 0:
        health_score -= 20
    health_score = max(0, min(100, health_score))

    return {
        "columns": cols,
        "metrics": {
            "Revenue": money(revenue_total),
            "Expenses": money(expense_total),
            "Net Profit": money(profit_total),
            "Profit Margin": f"{margin:.2f}%",
            "Expense Ratio": f"{expense_ratio:.2f}%",
            "Cash": money(cash_total),
            "Debt": money(debt_total),
            "Current Ratio": f"{current_ratio:.2f}" if current_ratio is not None else "N/A",
            "DSCR": f"{dscr:.2f}" if dscr is not None else "N/A",
            "Financial Health Score": f"{health_score}/100"
        },
        "raw": {
            "revenue": revenue_total,
            "expenses": expense_total,
            "profit": profit_total,
            "cash": cash_total,
            "debt": debt_total,
            "margin": margin,
            "expense_ratio": expense_ratio,
            "health_score": health_score,
            "dscr": dscr
        }
    }


def build_risk_signals(df, profile):
    signals = []
    numeric_df = df.select_dtypes(include="number")

    if int(df.duplicated().sum()) > 0:
        signals.append({
            "severity": "High",
            "area": "Accounting Automation",
            "finding": f"{int(df.duplicated().sum())} duplicate transaction rows detected.",
            "recommendation": "Review duplicates before posting journals or preparing reports."
        })

    missing_total = int(df.isna().sum().sum())
    if missing_total:
        signals.append({
            "severity": "Medium",
            "area": "Data Quality",
            "finding": f"{missing_total} missing values detected.",
            "recommendation": "Validate incomplete fields before audit or banking submission."
        })

    for column in numeric_df.columns:
        series = numeric_df[column].dropna()
        if len(series) < 4 or series.std() == 0:
            continue
        z_scores = ((series - series.mean()) / series.std()).abs()
        outlier_count = int((z_scores > 3).sum())
        if outlier_count:
            signals.append({
                "severity": "Medium",
                "area": "Fraud and Anomaly Detection",
                "finding": f"{outlier_count} unusual values found in {column}.",
                "recommendation": "Inspect supporting invoices, approvals, and posting dates."
            })

    raw = profile["raw"]
    if raw["margin"] < 5 and raw["revenue"] > 0:
        signals.append({
            "severity": "High",
            "area": "Profitability",
            "finding": "Profit margin is below 5%.",
            "recommendation": "Review pricing, direct costs, and operating expense controls."
        })

    if raw["dscr"] is not None and raw["dscr"] < 1.25:
        signals.append({
            "severity": "High",
            "area": "Banking Analysis",
            "finding": "Debt service coverage appears weak.",
            "recommendation": "Prepare cash flow support and debt repayment plan before loan review."
        })

    if not signals:
        signals.append({
            "severity": "Low",
            "area": "Control Review",
            "finding": "No major automated risk flags were detected.",
            "recommendation": "Continue periodic reconciliation and variance review."
        })

    return signals[:12]


def build_forecast(df, profile):
    date_col = find_date_column(df)
    revenue_col = profile["columns"]["revenue"]

    if not date_col or not revenue_col:
        return {
            "status": "unavailable",
            "narrative": "Forecast requires a date column and a revenue-like numeric column.",
            "table": [],
            "figure": None
        }

    date_series = safe_series(df, date_col)
    revenue_series = safe_series(df, revenue_col)

    if date_series is None or revenue_series is None:
        return {
            "status": "unavailable",
            "narrative": "Forecast could not safely read the detected date or revenue column.",
            "table": [],
            "figure": None
        }

    forecast_df = pd.DataFrame({
        "forecast_date": date_series,
        "forecast_revenue": revenue_series
    })
    forecast_df["forecast_date"] = pd.to_datetime(forecast_df["forecast_date"], errors="coerce")
    forecast_df["forecast_revenue"] = pd.to_numeric(forecast_df["forecast_revenue"], errors="coerce")
    forecast_df = forecast_df.dropna(subset=["forecast_date", "forecast_revenue"])
    if forecast_df.empty:
        return {
            "status": "unavailable",
            "narrative": "Forecast could not parse the detected date column.",
            "table": [],
            "figure": None
        }

    forecast_df = forecast_df.dropna(subset=["forecast_date"])
    forecast_df["period"] = forecast_df["forecast_date"].dt.to_period("M").dt.to_timestamp()
    monthly = forecast_df.groupby("period", as_index=False)["forecast_revenue"].sum().sort_values("period")
    monthly["type"] = "Actual"

    if len(monthly) >= 2:
        growth = monthly["forecast_revenue"].pct_change().replace([float("inf"), -float("inf")], pd.NA).dropna()
        avg_growth = float(growth.tail(6).mean()) if not growth.empty else 0.0
    else:
        avg_growth = 0.0

    last_period = monthly["period"].max()
    last_value = float(monthly["forecast_revenue"].iloc[-1])
    future_rows = []
    for step in range(1, 4):
        last_value = max(0.0, last_value * (1 + avg_growth))
        future_rows.append({
            "period": last_period + pd.DateOffset(months=step),
            "forecast_revenue": last_value,
            "type": "Forecast"
        })

    combined = pd.concat([monthly, pd.DataFrame(future_rows)], ignore_index=True)
    fig = px.line(combined, x="period", y="forecast_revenue", color="type", markers=True, title="Revenue Forecast")

    return {
        "status": "available",
        "narrative": f"Forecast uses recent monthly growth from {revenue_col}.",
        "table": combined.assign(period=combined["period"].dt.strftime("%Y-%m")).to_dict(orient="records"),
        "figure": fig.to_json()
    }


def build_recommendations(profile, risks):
    recommendations = []
    raw = profile["raw"]

    if raw["profit"] < 0:
        recommendations.append("Prioritize margin recovery: reduce discretionary expenses and review loss-making products or customers.")
    if raw["expense_ratio"] > 85:
        recommendations.append("Expense ratio is elevated; create budget owners and monthly variance thresholds.")
    if any(risk["area"] == "Data Quality" for risk in risks):
        recommendations.append("Complete data quality remediation before management reporting or audit circulation.")
    if raw["health_score"] >= 75:
        recommendations.append("Financial health appears strong; consider growth scenarios, working capital optimization, and banking readiness.")

    if not recommendations:
        recommendations.append("Maintain monthly close discipline, reconciliation review, and KPI monitoring.")

    return recommendations


def build_data_quality(df):
    total_cells = max(int(len(df) * len(df.columns)), 1)
    missing_values = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    completeness = max(0.0, 100.0 - (missing_values / total_cells * 100))
    duplicate_rate = (duplicate_rows / len(df) * 100) if len(df) else 0.0
    missing_by_column = df.isna().sum().sort_values(ascending=False)
    high_missing_columns = [
        {"column": str(column), "missing_values": int(value)}
        for column, value in missing_by_column.head(8).items()
        if int(value) > 0
    ]

    return {
        "completeness": f"{completeness:.1f}%",
        "duplicate_rate": f"{duplicate_rate:.1f}%",
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "high_missing_columns": high_missing_columns,
        "auditability": "Strong" if completeness >= 95 and duplicate_rows == 0 else "Review Required",
        "cleaning_actions": [
            "Standardized duplicate column names",
            "Detected numeric and categorical fields",
            "Converted preview nulls for JSON-safe reporting",
            "Profiled missing values and duplicate transactions"
        ]
    }


def build_budget_actual(df):
    budget_col = find_column(df, ["budget", "planned", "plan", "target"], numeric_only=True)
    actual_col = find_column(df, ["actual", "amount", "revenue", "sales", "expense", "cost"], numeric_only=True)

    if not budget_col or not actual_col or budget_col == actual_col:
        return {
            "status": "unavailable",
            "narrative": "Budget vs actual requires separate budget/planned and actual/amount columns.",
            "table": [],
            "variance": "N/A",
            "variance_pct": "N/A"
        }

    budget_total = float(df[budget_col].sum())
    actual_total = float(df[actual_col].sum())
    variance = actual_total - budget_total
    variance_pct = (variance / budget_total * 100) if budget_total else 0.0

    return {
        "status": "available",
        "narrative": f"Compared {actual_col} against {budget_col}.",
        "budget_total": money(budget_total),
        "actual_total": money(actual_total),
        "variance": money(variance),
        "variance_pct": f"{variance_pct:.2f}%",
        "table": [
            {"line_item": "Budget", "amount": budget_total},
            {"line_item": "Actual", "amount": actual_total},
            {"line_item": "Variance", "amount": variance}
        ]
    }


def build_executive_insights(profile, risks, quality, forecast):
    raw = profile["raw"]
    insights = []

    if raw["profit"] < 0:
        insights.append("Net profit is negative; prioritize margin recovery, pricing review, and expense controls.")
    elif raw["margin"] >= 20:
        insights.append("Profitability is healthy; evaluate growth investment and working-capital efficiency.")
    else:
        insights.append("Profitability is positive but should be monitored against budget, cash flow, and operating costs.")

    if quality["auditability"] != "Strong":
        insights.append("Data requires audit review because missing values or duplicate rows were detected.")

    high_risks = [risk for risk in risks if risk.get("severity") == "High"]
    if high_risks:
        insights.append(f"{len(high_risks)} high-severity financial or control risk signal(s) require management attention.")

    if forecast.get("status") == "available":
        insights.append("Forecasting is available and uses detected date and revenue-like fields.")
    else:
        insights.append("Forecasting needs a reliable date column plus revenue, expense, or cash-flow values.")

    return insights[:6]


def build_monthly_trend(df, date_col, value_col, title, series_name):
    date_series = safe_series(df, date_col)
    value_series = safe_series(df, value_col)

    if date_series is None or value_series is None:
        return None

    trend_df = pd.DataFrame({
        "period": date_series,
        "value": value_series,
    })

    trend_df["period"] = pd.to_datetime(
        trend_df["period"],
        errors="coerce",
    )

    trend_df["value"] = pd.to_numeric(
        trend_df["value"],
        errors="coerce",
    )

    trend_df = trend_df.dropna(subset=["period", "value"])

    if trend_df.empty:
        return None

    trend_df["month"] = (
        trend_df["period"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly = (
        trend_df.groupby("month", as_index=False)["value"]
        .sum()
        .sort_values("month")
    )

    return {
        "title": title,
        "chart_family": "time_series",
        "series_name": series_name,
        "data": {
            "x": monthly["month"].dt.strftime("%Y-%m").tolist(),
            "y": monthly["value"].round(2).tolist(),
        },
    }

def build_category_breakdown(df, group_col, value_col, title):
    group_series = safe_series(df, group_col)
    value_series = safe_series(df, value_col)
    if group_series is None or value_series is None:
        return None

    breakdown_df = pd.DataFrame({"category": group_series.astype(str), "value": value_series})
    breakdown_df["value"] = pd.to_numeric(breakdown_df["value"], errors="coerce")
    breakdown_df = breakdown_df.dropna(subset=["value"])
    if breakdown_df.empty:
        return None

    grouped = (
        breakdown_df.groupby("category", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)
        .head(10)
    )
    fig = px.bar(
        grouped,
        x="category",
        y="value",
        title=title,
        labels={"category": "Category", "value": "Amount"}
    )
    fig.update_traces(marker_color="#2563eb")
    return chart_payload(title, fig)


def build_pie_breakdown(df, group_col, value_col, title):
    group_series = safe_series(df, group_col)
    value_series = safe_series(df, value_col)
    if group_series is None or value_series is None:
        return None

    breakdown_df = pd.DataFrame({"category": group_series.astype(str), "value": value_series})
    breakdown_df["value"] = pd.to_numeric(breakdown_df["value"], errors="coerce")
    breakdown_df = breakdown_df.dropna(subset=["value"])
    if breakdown_df.empty:
        return None

    grouped = (
        breakdown_df.groupby("category", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)
        .head(8)
    )
    fig = px.pie(
        grouped,
        names="category",
        values="value",
        title=title,
        hole=0.45
    )
    return chart_payload(title, fig)


def find_group_column(df, keywords_list):
    categorical_columns = list(df.select_dtypes(include=["object", "category", "bool"]).columns)
    for keywords in keywords_list:
        column = find_column(df, keywords)
        if column:
            return column
    return categorical_columns[0] if categorical_columns else None


def build_executive_charts(df, profile):
    cols = profile["columns"]
    date_col = find_date_column(df)
    revenue_col = cols["revenue"]
    expense_col = cols["expense"]
    profit_col = cols["profit"]
    cash_col = cols["cash"]

    charts = {}

    if date_col and revenue_col:
        chart = build_monthly_trend(df, date_col, revenue_col, "Revenue Trend", "Revenue")
        if chart:
            charts["revenue_trend"] = chart

    profit_value_col = profit_col
    if not profit_value_col and revenue_col and expense_col:
        working_df = df.copy()
        working_df["_profit"] = (
            pd.to_numeric(safe_series(working_df, revenue_col), errors="coerce").fillna(0)
            - pd.to_numeric(safe_series(working_df, expense_col), errors="coerce").fillna(0)
        )
        if date_col:
            chart = build_monthly_trend(working_df, date_col, "_profit", "Profit Trend", "Profit")
            if chart:
                charts["profit_trend"] = chart
    elif date_col and profit_value_col:
        chart = build_monthly_trend(df, date_col, profit_value_col, "Profit Trend", "Profit")
        if chart:
            charts["profit_trend"] = chart

    cash_value_col = cash_col or profit_col or revenue_col
    if date_col and cash_value_col:
        chart = build_monthly_trend(df, date_col, cash_value_col, "Cash Flow Trend", "Cash Flow")
        if chart:
            charts["cash_flow_trend"] = chart

    expense_group = find_group_column(df, [
        ["category", "type", "class", "department", "dept"],
        ["vendor", "supplier", "merchant"],
        ["account", "ledger"],
        ["product", "item"]
    ])
    if expense_group and expense_col:
        chart = build_pie_breakdown(df, expense_group, expense_col, "Expense Breakdown")
        if chart:
            charts["expense_breakdown"] = chart

    region_col = find_group_column(df, [["region", "country", "state", "territory", "location"]])
    if region_col and revenue_col:
        chart = build_category_breakdown(df, region_col, revenue_col, "Sales by Region")
        if chart:
            charts["sales_by_region"] = chart

    customer_col = find_group_column(df, [["customer", "client", "buyer"]])
    if customer_col and revenue_col:
        chart = build_category_breakdown(df, customer_col, revenue_col, "Top Customers")
        if chart:
            charts["top_customers"] = chart

    product_col = find_group_column(df, [["product", "item", "sku", "service"]])
    if product_col and revenue_col:
        chart = build_category_breakdown(df, product_col, revenue_col, "Top Products")
        if chart:
            charts["top_products"] = chart

    return charts


def build_module_readiness(df, profile, forecast):
    has_numeric = len(df.select_dtypes(include="number").columns) > 0
    has_categories = len(df.select_dtypes(include=["object", "category", "bool"]).columns) > 0
    has_date = find_date_column(df) is not None
    has_debt = profile["columns"]["debt"] is not None
    has_cash = profile["columns"]["cash"] is not None

    return [
        {"module": "Executive Dashboard", "status": "Ready" if has_numeric else "Needs numeric fields"},
        {"module": "Financial Analytics", "status": "Ready" if has_numeric else "Needs financial amounts"},
        {"module": "Accounting Automation", "status": "Ready" if has_numeric or has_categories else "Needs transaction detail"},
        {"module": "AI Financial Copilot", "status": "Ready"},
        {"module": "Forecasting", "status": "Ready" if forecast.get("status") == "available" else "Needs date series"},
        {"module": "Risk Management", "status": "Ready" if has_numeric else "Limited"},
        {"module": "Banking Analysis", "status": "Ready" if has_debt or has_cash else "Limited"},
        {"module": "Reporting", "status": "Ready"}
    ]


@router.get("/dashboard")
def dashboard(file_id: str):
    df = get_dataframe()

    if df is None or get_file_id() != file_id:
        return JSONResponse(
            status_code=404,
            content={
                "type": "error",
                "result": "Uploaded file was not found. Please upload the CSV again."
            }
        )

    numeric_df = df.select_dtypes(include="number")
    categorical_df = df.select_dtypes(include=["object", "category", "bool"])
    missing_by_column = df.isna().sum().sort_values(ascending=False)

    metrics = {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "numeric_columns": int(len(numeric_df.columns)),
        "categorical_columns": int(len(categorical_df.columns)),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    }
    profile = build_financial_profile(df)
    risks = build_risk_signals(df, profile)
    try:
        forecast = build_forecast(df, profile)
    except Exception as exc:
        forecast = {
            "status": "unavailable",
            "narrative": f"Forecast could not be generated from this file: {exc}",
            "table": [],
            "figure": None
        }
    quality = build_data_quality(df)
    budget_actual = build_budget_actual(df)
    executive_insights = build_executive_insights(profile, risks, quality, forecast)
    module_readiness = build_module_readiness(df, profile, forecast)
    recommendations = build_recommendations(profile, risks)
    executive_charts = build_executive_charts(df, profile)

    charts = []

    if missing_by_column.sum() > 0:
        missing_chart = missing_by_column[missing_by_column > 0].reset_index()
        missing_chart.columns = ["column", "missing_values"]
        fig = px.bar(
            missing_chart,
            x="column",
            y="missing_values",
            title="Missing Values by Column"
        )
        charts.append(chart_payload("Missing Values", fig))

    for column in numeric_df.columns[:4]:
        fig = px.histogram(
            df,
            x=column,
            nbins=30,
            title=f"Distribution of {column}"
        )
        charts.append(chart_payload(f"{column} Distribution", fig))

    if len(numeric_df.columns) >= 2:
        corr = numeric_df.corr(numeric_only=True).round(2)
        fig = px.imshow(
            corr,
            text_auto=True,
            aspect="auto",
            title="Numeric Correlation"
        )
        charts.append(chart_payload("Correlation", fig))

    for column in categorical_df.columns[:4]:
        counts = df[column].astype(str).value_counts().head(10).reset_index()
        counts.columns = [column, "count"]
        fig = px.bar(
            counts,
            x=column,
            y="count",
            title=f"Top {column} Values"
        )
        charts.append(chart_payload(f"Top {column}", fig))

    preview = json_safe_preview(df)

    payload = sanitize_for_json({
        "type": "dashboard",
        "file_id": file_id,
        "file_name": get_file_name(),
        "metrics": metrics,
        "financial_metrics": profile["metrics"],
        "risk_signals": risks,
        "forecast": forecast,
        "data_quality": quality,
        "budget_actual": budget_actual,
        "executive_insights": executive_insights,
        "recommendations": recommendations,
        "modules": module_readiness,
        "columns": list(df.columns),
        "charts": charts,
        "executive_charts": executive_charts,
        "preview": preview
    })
    return payload
