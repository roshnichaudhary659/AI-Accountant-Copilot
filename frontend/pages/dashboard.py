import streamlit as st
import pandas as pd
import plotly.express as px

from components.ui import kpi_card
from services.dashboard_service import fetch_dashboard


def goto(page):
    st.session_state.page = page
    st.rerun()


def render(dashboard):
    st.title("Dashboard")
    st.caption(f"{st.session_state.entity} | {st.session_state.date_range} | {st.session_state.currency}")

    if not st.session_state.get("file_id"):
        st.info("Upload a dataset to activate the AI Accountant Copilot workspace.")
        col1, col2, col3 = st.columns(3)
        if col1.button("Upload Financial Data", type="primary", use_container_width=True):
            goto("Data Upload Center")
        if col2.button("Open AI Assistant", use_container_width=True):
            goto("AI Accountant")
        if col3.button("Configure Workspace", use_container_width=True):
            goto("Settings")
        return

    if not dashboard:
        with st.spinner("Building dashboard..."):
            dashboard = fetch_dashboard(st.session_state.file_id)
            st.session_state.dashboard = dashboard

    if dashboard.get("error"):
        st.error(dashboard["error"])
        return

    metrics = dashboard.get("metrics", {})
    financial_metrics = dashboard.get("financial_metrics", {})

    revenue = financial_metrics.get("Revenue", "N/A")
    expenses = financial_metrics.get("Expenses", "N/A")
    profit = financial_metrics.get("Net Profit", "N/A")
    cash = financial_metrics.get("Cash", financial_metrics.get("Cash Balance", "N/A"))
    tax = dashboard.get("budget_actual", {}).get("variance", "Modeled")
    receivables = "Modeled"
    payables = "Modeled"

    kpis = [
        ("Revenue", revenue),
        ("Expenses", expenses),
        ("Profit", profit),
        ("Cash Flow", cash),
        ("Tax Liability", tax),
        ("Outstanding Receivables", receivables),
        ("Payables", payables),
    ]

    cols = st.columns(4)
    for index, (label, value) in enumerate(kpis):
        with cols[index % 4]:
            st.markdown(kpi_card(label, value), unsafe_allow_html=True)

    st.divider()

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Interactive Financial Analytics")
        charts = dashboard.get("executive_charts", {})
        chart_options = {
            "Revenue Trend": "revenue_trend",
            "Profit Trend": "profit_trend",
            "Cash Flow Trend": "cash_flow_trend",
            "Expense Breakdown": "expense_breakdown",
        }
        selected = st.selectbox("Chart", list(chart_options.keys()))
        chart = charts.get(chart_options[selected])
        if chart:
            import plotly.io as pio
            st.plotly_chart(pio.from_json(chart["figure"]), use_container_width=True)
        else:
            sample = pd.DataFrame({
                "period": ["Jan", "Feb", "Mar", "Apr"],
                "amount": [100, 120, 95, 140],
            })
            st.plotly_chart(px.line(sample, x="period", y="amount", markers=True, title=selected), use_container_width=True)

    with right:
        st.subheader("Notifications")
        for note in st.session_state.get("notifications", []):
            st.info(note)
        st.subheader("Data Quality")
        st.metric("Rows", metrics.get("rows", 0))
        st.metric("Missing Values", metrics.get("missing_values", 0))
        st.metric("Duplicate Rows", metrics.get("duplicate_rows", 0))

    st.divider()

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.subheader("Executive Summary")
        for insight in dashboard.get("executive_insights", []):
            st.write(f"- {insight}")
    with col_b:
        st.subheader("Recent Activities")
        activities = [
            "Dashboard refreshed from uploaded dataset.",
            "Financial KPIs calculated.",
            "Audit and anomaly checks available.",
            "Reports ready for generation.",
        ]
        for activity in activities:
            st.write(f"- {activity}")
    with col_c:
        st.subheader("Quick Actions")
        if st.button("Ask AI Chartered Accountant", use_container_width=True):
            goto("AI Accountant")
        if st.button("Generate Management Report", use_container_width=True):
            goto("Document Generator")
        if st.button("Run Audit Review", use_container_width=True):
            goto("Audit & Risk Management")
        if st.button("Prepare Tax Summary", use_container_width=True):
            goto("Tax & Compliance")

    st.subheader("Financial Summary Table")
    st.dataframe(
        pd.DataFrame(
            [{"Metric": key, "Value": value} for key, value in financial_metrics.items()]
        ),
        use_container_width=True,
    )
