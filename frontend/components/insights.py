import streamlit as st

from components.ui import panel_start


def insight_section(title, items, css_class="insight-item"):
    """
    Renders a grouped insight section (Key Findings, Risks, etc.)
    """
    if not items:
        return

    st.markdown(
        f"""
        <div class="insight-section">
            <div class="insight-section-title">{title}</div>
        """,
        unsafe_allow_html=True,
    )

    for item in items:
        st.markdown(
            f'<div class="{css_class}">{item}</div>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def ai_insights_panel(dashboard):
    """
    Full AI Insights panel extracted from dashboard logic
    """

    if not dashboard:
        return

    insights = dashboard.get("executive_insights", [])
    risks = dashboard.get("risk_signals", [])
    recommendations = dashboard.get("recommendations", [])
    forecast = dashboard.get("forecast", {})

    # ---- Derived categories ----
    anomalies = [
        r.get("finding", "")
        for r in risks
        if r.get("area") in (
            "Fraud and Anomaly Detection",
            "Accounting Automation",
            "Data Quality",
        )
    ]

    risk_items = [
        r.get("finding", "")
        for r in risks
        if r.get("severity") in ("High", "Medium")
    ]

    forecast_alert = forecast.get(
        "narrative",
        "Forecast requires a reliable date series.",
    )

    # ---- Panel UI ----
    panel_start(
        "AI Insights",
        "Findings · anomalies · opportunities · risks · forecast alerts",
        "Live",
    )

    insight_section(
        "Key Findings",
        insights[:3],
        "insight-item insight-info",
    )

    insight_section(
        "Anomalies",
        anomalies[:2] or ["No material anomalies detected in current period."],
        "insight-item insight-alert",
    )

    insight_section(
        "Opportunities",
        recommendations[:2],
        "insight-item insight-opp",
    )

    insight_section(
        "Risks",
        risk_items[:2],
        "insight-item insight-risk",
    )

    insight_section(
        "Forecast Alerts",
        [forecast_alert],
        "insight-item insight-alert",
    )

    # close panel (from ui.py if you created it)
    st.markdown("</div>", unsafe_allow_html=True)