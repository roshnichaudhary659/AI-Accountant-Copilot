import streamlit as st

from core.api import post
from pages import (
    dashboard,
    upload,
    clean,
    visualizations,
    analytics,
    audit,
    accountant,
    tax_compliance,
    document_generator,
    forecasting,
    clients,
    activity_logs,
    settings,
)

def render_workspace():
    page = st.session_state.page

    if page == "Dashboard":
        dashboard.render(st.session_state.dashboard)
    elif page == "Data Upload Center":
        upload.render()
    elif page == "Financial Analytics":
        analytics.render()
    elif page == "AI Accountant":
        accountant.render()
    elif page == "Reports Center":
        render()
    elif page == "Tax & Compliance":
        tax_compliance.render()
    elif page == "Audit & Risk Management":
        audit.render()
    elif page == "Document Generator":
        document_generator.render()
    elif page == "Forecasting & Budgeting":
        forecasting.render()
    elif page == "Client Management":
        clients.render()
    elif page == "Activity Logs":
        activity_logs.render()
    elif page == "Analyze & Clean":
        clean.render()
    elif page == "Visualizations":
        visualizations.render(st.session_state.dashboard)
    elif page == "Settings":
        settings.render(st.session_state.dashboard or {})


def render():
    st.title("Reports")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    report_type = st.selectbox(
        "Report Type",
        [
            "Financial Summary Report",
            "Audit Findings Report",
            "Data Quality Report",
            "Management Pack",
        ],
    )
    fmt = st.selectbox("Format", ["excel", "csv"], format_func=str.upper)

    if st.button("Generate Report", type="primary"):
        with st.spinner("Generating report..."):
            response = post(
                "/reports/generate",
                json={
                    "file_id": st.session_state.file_id,
                    "report_type": report_type,
                    "format": fmt,
                },
                timeout=(5, 120),
            )

        if response.status_code != 200:
            st.error(response.text)
            return

        extension = "xlsx" if fmt == "excel" else "csv"
        mime = (
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            if fmt == "excel"
            else "text/csv"
        )
        filename = f"{report_type.replace(' ', '_')}.{extension}"

        st.download_button(
            "Download Report",
            data=response.content,
            file_name=filename,
            mime=mime,
            use_container_width=True,
        )
