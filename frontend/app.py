import streamlit as st

from core.state import init_state
from core.theme import apply_theme
from components.layout import render_sidebar, render_topbar
from pages import reports


def main():

 
    st.set_page_config(
        page_title="AI Accountant Copilot",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

 
    st.markdown(
        """
        <style>
        section[data-testid="stSidebarNav"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    
    init_state()
    apply_theme()

  
    render_sidebar()
    render_topbar()

    reports.render_workspace()


if __name__ == "__main__":
    main()