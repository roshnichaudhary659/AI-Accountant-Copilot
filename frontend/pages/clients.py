import pandas as pd
import streamlit as st

from services.workspace_service import fetch_clients


def render():
    st.title("Client Management")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    if not st.session_state.get("clients"):
        with st.spinner("Preparing client workspace..."):
            st.session_state.clients = fetch_clients(st.session_state.file_id)

    data = st.session_state.clients or {}
    summary = data.get("summary", {})
    cols = st.columns(3)
    cols[0].metric("Active Clients", summary.get("active_clients", 0))
    cols[1].metric("Top Client", summary.get("top_client", "N/A"))
    cols[2].metric("Receivables", summary.get("receivables", "N/A"))

    status_filter = st.selectbox("Status Filter", ["All", "Priority", "Active"])
    clients = pd.DataFrame(data.get("clients", []))
    if not clients.empty and status_filter != "All":
        clients = clients[clients["status"] == status_filter]
    st.dataframe(clients, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    if col1.button("Create Review Task", use_container_width=True):
        st.success("Review task added to the activity queue.")
    if col2.button("Prepare Client Pack", use_container_width=True):
        st.session_state.page = "Document Generator"
        st.rerun()
    if col3.button("Refresh Clients", use_container_width=True):
        st.session_state.clients = None
        st.rerun()
