import pandas as pd
import plotly.express as px
import streamlit as st

from services.workspace_service import fetch_forecasting


def render():
    st.title("Forecasting & Budgeting")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    scenario = st.selectbox("Scenario", ["Base", "Optimistic", "Conservative"])
    refresh = st.button("Recalculate Forecast")

    if refresh:
        st.session_state.forecasting = None

    if not st.session_state.get("forecasting"):
        with st.spinner("Building forecast and budget..."):
            st.session_state.forecasting = fetch_forecasting(st.session_state.file_id)

    data = st.session_state.forecasting or {}
    forecast = pd.DataFrame(data.get("forecast", []))
    budget = pd.DataFrame(data.get("budget", []))

    if not forecast.empty:
        multiplier = {"Base": 1.0, "Optimistic": 1.12, "Conservative": 0.9}[scenario]
        forecast["forecast_revenue"] = forecast["forecast_revenue"] * multiplier
        fig = px.line(forecast, x="period", y="forecast_revenue", markers=True, title=f"{scenario} Revenue Forecast")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(forecast, use_container_width=True)
    else:
        st.info("Forecast unavailable for this dataset.")

    st.subheader("Budget Plan")
    st.dataframe(budget, use_container_width=True)

    st.subheader("Forecast Insights")
    for insight in data.get("insights", []):
        st.write(f"- {insight}")
