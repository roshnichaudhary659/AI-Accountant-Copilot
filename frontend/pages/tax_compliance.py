import pandas as pd
import streamlit as st

from services.workspace_service import fetch_tax_compliance


def render():
    st.title("Tax & Compliance")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    if st.button("Refresh Compliance", use_container_width=False):
        st.session_state.tax_compliance = None

    if not st.session_state.get("tax_compliance"):
        with st.spinner("Computing tax and compliance position..."):
            st.session_state.tax_compliance = fetch_tax_compliance(st.session_state.file_id)

    data = st.session_state.tax_compliance or {}
    summary = data.get("summary", {})

    cols = st.columns(4)
    cols[0].metric("Taxable Sales", summary.get("taxable_sales", "N/A"))
    cols[1].metric("GST/VAT Liability", summary.get("gst_vat_liability", "N/A"))
    cols[2].metric("Income Tax Estimate", summary.get("estimated_income_tax", "N/A"))
    cols[3].metric("Effective Tax Rate", summary.get("effective_tax_rate", "N/A"))

    st.subheader("Compliance Tracker")
    st.dataframe(pd.DataFrame(data.get("obligations", [])), use_container_width=True)

    st.subheader("Tax Recommendations")
    for item in data.get("recommendations", []):
        st.write(f"- {item}")
