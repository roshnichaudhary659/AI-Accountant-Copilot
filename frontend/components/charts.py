import streamlit as st
import plotly.io as pio
import plotly.graph_objects as go


def render_chart(dashboard, chart_key, fallback_title, metric, horizontal=False):
    executive = dashboard.get("executive_charts", {})
    chart = executive.get(chart_key)

    # =========================
    # Backend chart rendering
    # =========================
    if chart:
        try:
            fig = pio.from_json(chart.get("figure", "{}"))
            fig.update_layout(title=chart.get("title", fallback_title))
            st.plotly_chart(fig, use_container_width=True)
            return
        except Exception:
            pass

    # =========================
    # Fallback chart
    # =========================
    st.info(f"Showing fallback: {fallback_title}")

    fig = go.Figure()

    labels = ["A", "B", "C", "D", "E"]
    values = [10, 20, 30, 25, 15]

    if horizontal:
        fig.add_trace(go.Bar(y=labels, x=values, orientation="h"))
    else:
        fig.add_trace(go.Bar(x=labels, y=values))

    fig.update_layout(title=fallback_title)

    st.plotly_chart(fig, use_container_width=True)