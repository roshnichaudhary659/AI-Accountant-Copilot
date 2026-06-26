import pandas as pd
import streamlit as st

from services.workspace_service import fetch_activity


def render():
    st.title("Activity Logs")

    if not st.session_state.get("file_id"):
        st.warning("Upload a dataset first.")
        return

    if st.button("Refresh Activity", use_container_width=False):
        st.session_state.activity = None

    if not st.session_state.get("activity"):
        with st.spinner("Loading activity stream..."):
            st.session_state.activity = fetch_activity(st.session_state.file_id)

    activities = pd.DataFrame((st.session_state.activity or {}).get("activities", []))
    module_filter = st.selectbox("Module", ["All"] + sorted(activities["module"].unique().tolist()) if not activities.empty else ["All"])
    if module_filter != "All" and not activities.empty:
        activities = activities[activities["module"] == module_filter]

    st.dataframe(activities, use_container_width=True)
