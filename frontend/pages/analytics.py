import streamlit as st
import pandas as pd
from services.analytics_service import fetch_analytics

def render():
    st.title("Financial Analytics")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    if not st.session_state.get("accounting_analytics"):
        with st.spinner("Generating accounting analytics..."):
            st.session_state.accounting_analytics = fetch_analytics(
                st.session_state.file_id
            )

    analytics = st.session_state.get("accounting_analytics") or {}

    kpis = analytics.get("kpis", {})
    analyses = analytics.get("analyses", {})
    insights = analytics.get("insights", [])

    # =========================
    # KPI Section
    # =========================
    st.subheader("Key Accounting KPIs")

    if kpis:
        cols = st.columns(4)
        for i, (key, value) in enumerate(list(kpis.items())[:8]):
            cols[i % 4].metric(label=key, value=value)
    else:
        st.info("No KPI data available. Upload dataset to generate analytics.")

    st.divider()

    # =========================
    # Analysis Section
    # =========================
    st.subheader("Financial Analysis Modules")

    if analyses:
        rows = []

        for key, val in analyses.items():
            if isinstance(val, dict) and "total" in val:
                rows.append(
                    {
                        "Analysis": key.replace("_", " ").title(),
                        "Total": val.get("total", "N/A"),
                        "Column": val.get("column", "N/A"),
                    }
                )

        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True)

        # Budget vs Actual (special case)
        if "budget_vs_actual" in analyses:
            st.markdown("### Budget vs Actual")
            st.json(analyses["budget_vs_actual"])
    else:
        st.warning("No financial analysis available.")

    st.divider()

    # =========================
    # AI Insights Section
    # =========================
    st.subheader("AI Accounting Insights")

    if insights:
        for insight in insights:
            st.markdown(
                f"""
                <div class="insight-item">
                    {insight}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No insights generated yet.")

    st.divider()

    # =========================
    # Ratio Analysis Section
    # =========================
    st.subheader("Ratio Analysis")

    ratio_keys = [
        "Gross Profit Margin",
        "Net Profit Margin",
        "Operating Margin",
        "Current Ratio",
        "Quick Ratio",
        "Debt Ratio",
        "Return on Assets",
        "Return on Equity",
    ]

    ratio_rows = [
        {
            "Ratio": k,
            "Value": kpis.get(k, "N/A"),
        }
        for k in ratio_keys
    ]

    st.dataframe(pd.DataFrame(ratio_rows), use_container_width=True)
