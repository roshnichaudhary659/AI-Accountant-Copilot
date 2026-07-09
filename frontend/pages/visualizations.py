import streamlit as st

from services.dashboard_service import fetch_dashboard
from components.charts import render_chart


def render(dashboard=None):
    st.title("Visualizations")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    # =========================
    # Load dashboard data
    # =========================
    if dashboard:
        st.session_state.dashboard = dashboard

    if not st.session_state.get("dashboard"):
        dashboard = fetch_dashboard(st.session_state.file_id)
        st.session_state.dashboard = dashboard

    dashboard = st.session_state.dashboard or {}

    st.subheader("Interactive Financial Visuals")

    # =========================
    # Chart selector
    # =========================
    chart_type = st.selectbox(
        "Select Visualization Type",
        ["Line", "Bar", "Pie", "Area", "Histogram"],
    )

    st.caption(f"Current view: {chart_type}")

    # =========================
    # Revenue Trend
    # =========================
    st.subheader("Revenue Trend")

    render_chart(
        dashboard,
        chart_key="revenue_trend",
        fallback_title="Revenue Trend",
        metric="Revenue",
        chart_type=chart_type,
    )

    # =========================
    # Profit Trend
    # =========================
    st.subheader("Profit Trend")

    render_chart(
        dashboard,
        chart_key="profit_trend",
        fallback_title="Profit Trend",
        metric="Profit",
        chart_type=chart_type,
    )

    # =========================
    # Cash Flow Trend
    # =========================
    st.subheader("Cash Flow Trend")

    render_chart(
        dashboard,
        chart_key="cash_flow_trend",
        fallback_title="Cash Flow Trend",
        metric="Cash Flow",
        chart_type=chart_type,  
    )

    # =========================
    # Expense Breakdown
    # =========================
    st.subheader("Expense Breakdown")

    render_chart(
        dashboard,
        chart_key="expense_breakdown",
        fallback_title="Expense Breakdown",
        metric="Expenses",
        chart_type=chart_type,
    )

    # =========================
    # Horizontal analytics
    # =========================
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Sales by Region")
        render_chart(
            dashboard,
            chart_key="sales_by_region",
            fallback_title="Sales by Region",
            metric="Revenue",
            chart_type=chart_type,
        )

    with col2:
        st.subheader("Top Customers")
        render_chart(
            dashboard,
            chart_key="top_customers",
            fallback_title="Top Customers",
            metric="Revenue",
            horizontal=True,
            chart_type=chart_type,
        )

    with col3:
        st.subheader("Top Vendors")
        render_chart(
            dashboard,
            chart_key="top_vendors",
            fallback_title="Top Vendors",
            metric="Spend",
            horizontal=True,
            chart_type=chart_type,
        )
