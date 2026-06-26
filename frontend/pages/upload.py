import streamlit as st
import pandas as pd

from services.upload_services import upload_file_to_backend


def render():
    st.title("Data Upload Center")

    st.subheader("Import Financial Dataset or Accounting Document")

    file = st.file_uploader(
        "Drag and drop CSV, Excel, PDF invoices, bank statements, GST/VAT reports, ledger exports, or TXT/TSV files",
        type=["csv", "xlsx", "xls", "pdf", "txt", "tsv"],
    )

    # =========================
    # Clear dataset
    # =========================
    if st.session_state.get("file_id") and st.button("Clear Data Source"):
        for key in [
            "file_id",
            "file_name",
            "dashboard",
            "upload_summary",
            "cleaning_profile",
            "accounting_analytics",
            "audit_report",
            "chat_history",
        ]:
            st.session_state[key] = [] if key == "chat_history" else None

        st.rerun()

    # =========================
    # Upload handler
    # =========================
    if file is not None:
        if st.session_state.get("file_name") != file.name:
            with st.spinner("Uploading and analyzing file..."):
                result = upload_file_to_backend(file)

            # Check if upload was successful
            if result.get("file_id") is None:
                st.error(result.get("summary", "Upload failed. Please try again."))
            else:
                # store session state
                st.session_state.file_id = result.get("file_id")
                st.session_state.file_name = file.name
                st.session_state.upload_summary = result.get("result", {})

                # reset downstream modules
                st.session_state.dashboard = None
                st.session_state.cleaning_profile = None
                st.session_state.accounting_analytics = None
                st.session_state.audit_report = None
                st.session_state.chat_history = []

                summary = result.get("summary") or result.get("result", {}).get("summary")
                st.success(summary or "Upload successful")

                st.rerun()

    # =========================
    # Upload summary
    # =========================
    if st.session_state.get("upload_summary"):
        summary = st.session_state.upload_summary

        st.subheader("Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("File Type", summary.get("file_type", "N/A"))
        col2.metric("Rows", summary.get("rows", 0))
        col3.metric("Columns", len(summary.get("columns", [])))
        col4.metric("Extension", summary.get("extension", "N/A"))

        st.write(summary.get("summary", ""))

        # =========================
        # Preview data
        # =========================
        preview = summary.get("preview", [])

        if preview:
            st.subheader("Data Preview")
            st.dataframe(pd.DataFrame(preview), use_container_width=True)
        else:
            st.info("No preview available yet.")
    else:
        st.info("Upload a dataset to begin analysis.")
