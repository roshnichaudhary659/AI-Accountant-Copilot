import streamlit as st
import pandas as pd

from services.audit_service import fetch_audit


def render():
    st.title("Audit & Risk Management")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    if not st.session_state.get("audit_report"):
        with st.spinner("Running audit checks..."):
            st.session_state.audit_report = fetch_audit(st.session_state.file_id)

    audit = st.session_state.get("audit_report") or {}

    overall_risk = audit.get("overall_risk", "N/A")
    findings = audit.get("findings", [])
    risks = audit.get("risk_indicators", [])
    reconciliation = audit.get("reconciliation", [])
    duplicates = audit.get("duplicate_sample", [])

    # =========================
    # KPI Summary
    # =========================
    st.subheader("Audit Summary")

    cols = st.columns(3)

    cols[0].metric("Overall Risk", overall_risk)
    cols[1].metric("Findings", len(findings))
    cols[2].metric("Risk Indicators", len(risks))

    st.divider()

    # =========================
    # Audit Findings
    # =========================
    st.subheader("Audit Findings")

    if findings:
        st.dataframe(pd.DataFrame(findings), use_container_width=True)
    else:
        st.success("No audit findings detected.")

    st.divider()

    # =========================
    # Reconciliation Section
    # =========================
    st.subheader("Reconciliation Check")

    if reconciliation:
        st.dataframe(pd.DataFrame(reconciliation), use_container_width=True)
    else:
        st.info(
            "No reconciliation data available. "
            "Ensure dataset contains debit/credit columns."
        )

    st.divider()

    # =========================
    # Risk Indicators
    # =========================
    st.subheader("Risk Indicators")

    if risks:
        st.dataframe(pd.DataFrame(risks), use_container_width=True)
    else:
        st.success("No risk indicators detected.")

    st.divider()

    # =========================
    # Duplicate Detection
    # =========================
    st.subheader("Duplicate Transactions Sample")

    if duplicates:
        st.dataframe(pd.DataFrame(duplicates), use_container_width=True)
    else:
        st.info("No duplicate samples found.")
