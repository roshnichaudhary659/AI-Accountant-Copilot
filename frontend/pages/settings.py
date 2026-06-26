import streamlit as st
import pandas as pd

from core.config import (
    SUPPORTED_CURRENCIES,
)


def sync_setting(source_key, target_key):
    st.session_state[target_key] = st.session_state[source_key]


def setting_selectbox(label, options, state_key, widget_key):
    current = st.session_state.get(state_key, options[0])
    if current not in options:
        current = options[0]

    if widget_key not in st.session_state:
        st.session_state[widget_key] = current

    return st.selectbox(
        label,
        options,
        key=widget_key,
        on_change=sync_setting,
        args=(widget_key, state_key),
    )


def render(dashboard=None):
    st.title("Settings")

    # =========================
    # Workspace Settings
    # =========================
    st.subheader("Workspace Configuration")

    col1, col2, col3 = st.columns(3)

    with col1:
        setting_selectbox(
            "Default Currency",
            SUPPORTED_CURRENCIES,
            "currency",
            "settings_currency",
        )

        setting_selectbox(
            "Fiscal Year Start",
            ["January", "April", "July", "October"],
            "fiscal_year_start",
            "settings_fiscal_year_start",
        )

    with col2:
        setting_selectbox(
            "Default Entity",
            ["Consolidated", "Parent Co", "Subsidiary A", "Subsidiary B"],
            "entity",
            "settings_entity",
        )


    with col3:
        setting_selectbox(
            "User Role",
            ["CFO", "Accountant", "Auditor", "Analyst", "Loan Officer"],
            "role",
            "settings_role",
        )

        setting_selectbox(
            "Data Retention",
            ["90 days", "1 year", "3 years", "7 years"],
            "data_retention",
            "settings_data_retention",
        )

    st.divider()

    # =========================
    # Feature Toggles
    # =========================
    st.subheader("Feature Controls")

    col4, col5, col6 = st.columns(3)

    with col4:
        st.checkbox(
            "Require approval for journal entries",
            value=True,
            key="approval_required",
        )

        st.checkbox(
            "Enable anomaly detection queue",
            value=True,
            key="anomaly_queue",
        )

    with col5:
        st.checkbox(
            "Enable audit reporting",
            value=True,
            key="audit_enabled",
        )

        st.checkbox(
            "Enable scheduled reports",
            value=False,
            key="scheduled_reports",
        )

    with col6:
        st.checkbox(
            "Enable AI insights engine",
            value=True,
            key="ai_insights",
        )

        st.checkbox(
            "Enable real-time analytics refresh",
            value=False,
            key="realtime_refresh",
        )

    st.divider()

    # =========================
    # System Info
    # =========================
    st.subheader("System Status")

    st.info("All systems operational")

    st.write("Current Configuration Snapshot:")

    config_snapshot = {
        "currency": st.session_state.currency,
        "entity": st.session_state.entity,
        "theme": "Dark",
        "role": st.session_state.get("role"),
        "retention": st.session_state.get("data_retention"),
    }

    st.json(config_snapshot)

    st.divider()

    # =========================
    # Module readiness (from backend)
    # =========================
    if dashboard and dashboard.get("modules"):
        st.subheader("Module Readiness")

        st.dataframe(
            pd.DataFrame(dashboard["modules"]),
            use_container_width=True,
        )
