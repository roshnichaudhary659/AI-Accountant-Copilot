import streamlit as st

def render_sidebar():
    st.sidebar.success("Sidebar Loaded")
    st.sidebar.title("AI Accountant Copilot")
    st.sidebar.caption("Enterprise CA Workspace")

    pages = [
        "Dashboard",
        "Data Upload Center",
        "Financial Analytics",
        "AI Accountant",
        "Reports Center",
        "Tax & Compliance",
        "Audit & Risk Management",
        "Document Generator",
        "Forecasting & Budgeting",
        "Client Management",
        "Activity Logs",
        "Analyze & Clean",
        "Visualizations",
        "Settings",
    ]

    st.session_state.page = st.sidebar.radio("Navigation", pages)

    # Theme selector
    selected_theme = st.sidebar.selectbox(
        "Theme",
        ["Dark", "Light"],
        #index=0 if st.session_state.get("theme", "Dark") == "Dark" else 1,
        key="theme_selector",
        #label_visibility="collapsed",
    )

    if selected_theme != st.session_state.get("theme","Dark"):
        st.session_state["theme"] = selected_theme
        st.rerun()

    st.sidebar.divider()

    st.sidebar.selectbox(
        "Entity",
        ["Consolidated", "Parent Co", "Subsidiary A", "Subsidiary B"],
        key="entity",
    )

    st.sidebar.selectbox(
        "Date Range",
        ["FY 2026", "This Quarter", "This Month", "Last 12 Months"],
        key="date_range",
    )

    st.sidebar.selectbox(
        "Currency",
        ["USD", "NPR", "INR", "EUR", "GBP"],
        key="currency",
    )

    if st.sidebar.button("Refresh Workspace", use_container_width=True):
        for key in [
            "dashboard",
            "accounting_analytics",
            "audit_report",
            "tax_compliance",
            "forecasting",
            "clients",
            "activity",
        ]:
            st.session_state[key] = None

        st.rerun()


def render_topbar():
    col1, col2, col3, col4 = st.columns([12, 1, 1, 1])

    with col1:
        st.text_input(
            "",
            key="global_search",
            placeholder="🔍 Search reports, clients, taxes, anomalies...",
            label_visibility="collapsed",
        )

    with col2:
        st.button(f"🔔 {len(st.session_state.get('notifications', []))}",
                  use_container_width=True)

    with col3:
        st.button("⚙️", use_container_width=True)

    with col4:
        st.button("👤", use_container_width=True)