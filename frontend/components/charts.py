import streamlit as st
import plotly.express as px


def render_chart(
    dashboard,
    chart_key,
    fallback_title,
    metric,
    chart_type="Line",
    horizontal=False,
):
    executive = dashboard.get("executive_charts", {})
    chart = executive.get(chart_key)

    if not chart:
        st.info(f"No data available for {fallback_title}")
        return

    data = chart.get("data", {})
    family = chart.get("chart_family")

    # -----------------------
    # Time series
    # -----------------------
    if family == "time_series":
        x = data["x"]
        y = data["y"]

        if chart_type == "Line":
            fig = px.line(x=x, y=y)

        elif chart_type == "Area":
            fig = px.area(x=x, y=y)

        elif chart_type == "Bar":
            fig = px.bar(x=x, y=y)

        elif chart_type == "Histogram":
            fig = px.histogram(x=y)

        elif chart_type == "Pie":
            fig = px.pie(
                names=x,
                values=y,
            )

        fig.update_layout(title=chart["title"])
        st.plotly_chart(fig, use_container_width=True)
        return

    # -----------------------
    # Category charts
    # -----------------------
    if family == "category":
        x = data["x"]
        y = data["y"]

        if chart_type == "Pie":
            fig = px.pie(
                names=x,
                values=y,
            )

        elif horizontal:
            fig = px.bar(
                x=y,
                y=x,
                orientation="h",
            )

        elif chart_type == "Histogram":
            fig = px.histogram(x=y)

        elif chart_type == "Area":
            fig = px.area(x=x, y=y)

        elif chart_type == "Line":
            fig = px.line(x=x, y=y)

        else:
            fig = px.bar(x=x, y=y)

        fig.update_layout(title=chart["title"])
        st.plotly_chart(fig, use_container_width=True)
        return

    # -----------------------
    # Pie charts
    # -----------------------
    if family == "pie":
        labels = data["labels"]
        values = data["values"]

        if chart_type == "Pie":
            fig = px.pie(
                names=labels,
                values=values,
            )
        elif chart_type == "Bar":
            fig = px.bar(
                x=labels,
                y=values,
            )
        elif chart_type == "Line":
            fig = px.line(
                x=labels,
                y=values,
            )
        elif chart_type == "Area":
            fig = px.area(
                x=labels,
                y=values,
            )
        else:
            fig = px.histogram(x=values)

        fig.update_layout(title=chart["title"])
        st.plotly_chart(fig, use_container_width=True)