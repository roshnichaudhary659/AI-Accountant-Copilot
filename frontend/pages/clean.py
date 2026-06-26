import streamlit as st
import pandas as pd

from services.cleaning_service import (
    fetch_cleaning_profile,
    apply_cleaning_actions,
)


def render():
    st.title("Analyze & Clean Data")

    # =========================
    # Load profile
    # =========================
    if not st.session_state.get("cleaning_profile"):
        if st.session_state.file_id:
            profile = fetch_cleaning_profile(st.session_state.file_id)
            st.session_state.cleaning_profile = profile
        else:
            st.warning("Upload a dataset first.")
            return

    profile = st.session_state.cleaning_profile or {}

    current = profile.get("current", {}).get("statistics", {})

    # =========================
    # KPI Metrics
    # =========================
    st.subheader("Data Quality Overview")

    cols = st.columns(5)

    cols[0].metric("Total Rows", current.get("total_rows", 0))
    cols[1].metric("Total Columns", current.get("total_columns", 0))
    cols[2].metric("Missing Values", current.get("missing_values", 0))
    cols[3].metric("Duplicates", current.get("duplicate_count", 0))
    cols[4].metric("Quality Score", current.get("quality_score", "N/A"))

    st.divider()

    # =========================
    # Issues Table
    # =========================
    st.subheader("Detected Data Issues")

    issues = profile.get("current", {}).get("issues", [])

    if issues:
        st.dataframe(pd.DataFrame(issues), use_container_width=True)
    else:
        st.success("No major data quality issues detected.")

    st.divider()

    # =========================
    # Cleaning Actions
    # =========================
    st.subheader("One-Click Data Cleaning")

    col1, col2, col3 = st.columns(3)

    if col1.button("Remove Duplicates", use_container_width=True):
        apply_cleaning_actions(st.session_state.file_id, ["remove_duplicates"])
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    if col2.button("Fill Missing Values", use_container_width=True):
        apply_cleaning_actions(st.session_state.file_id, ["fill_missing"])
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    if col3.button("Standardize Dates", use_container_width=True):
        apply_cleaning_actions(st.session_state.file_id, ["standardize_dates"])
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    col4, col5, col6 = st.columns(3)

    if col4.button("Fix Formatting", use_container_width=True):
        apply_cleaning_actions(st.session_state.file_id, ["fix_formatting"])
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    if col5.button("Convert Data Types", use_container_width=True):
        apply_cleaning_actions(st.session_state.file_id, ["convert_types"])
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    if col6.button("Full Clean", use_container_width=True):
        apply_cleaning_actions(
            st.session_state.file_id,
            [
                "remove_duplicates",
                "fill_missing",
                "standardize_dates",
                "fix_formatting",
                "convert_types",
            ],
        )
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    st.divider()

    if st.button("Reset to Original Dataset", type="secondary"):
        apply_cleaning_actions(st.session_state.file_id, ["reset"])
        st.session_state.cleaning_profile = fetch_cleaning_profile(st.session_state.file_id)
        st.rerun()

    # =========================
    # Download cleaned data
    # =========================
    st.subheader("Export Cleaned Dataset")

    download_url = (
        f"{st.session_state.get('api_base', 'http://localhost:8000')}"
        f"/cleaning/download?file_id={st.session_state.file_id}&format=csv"
    )

    st.markdown(f"[Download Cleaned CSV]({download_url})")

    st.divider()

    # =========================
    # Preview tables
    # =========================
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Original Data Preview")

        original = profile.get("preview_original", [])
        if original:
            st.dataframe(pd.DataFrame(original), use_container_width=True)
        else:
            st.info("No original preview available.")

    with col_right:
        st.subheader("Cleaned Data Preview")

        cleaned = profile.get("preview_current", [])
        if cleaned:
            st.dataframe(pd.DataFrame(cleaned), use_container_width=True)
        else:
            st.info("No cleaned preview available.")
