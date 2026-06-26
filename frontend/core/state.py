import streamlit as st

def init_state():
    defaults = {
        "file_id": None,
        "file_name": None,
        "dashboard": None,
        "cleaning_profile": None,
        "accounting_analytics": None,
        "audit_report": None,
        "tax_compliance": None,
        "forecasting": None,
        "clients": None,
        "activity": None,
        "upload_summary": None,
        "accounting_result": None,
        "chat_result": None,
        "chat_history": [],
        "page": "Dashboard",
        "theme": "Dark",
        "date_range": "FY 2026",
        "entity": "Consolidated",
        "currency": "USD",
        "global_search": "",
        "notifications": [
            "Monthly close checklist is ready for review.",
            "Upload current bank statement to refresh reconciliation.",
            "Tax provision should be reviewed before filing.",
        ],
    }

    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
