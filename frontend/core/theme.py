import streamlit as st


def apply_theme():
    theme = st.session_state.get("theme", "Dark")
    dark = theme == "Dark"

    colors = {
        "bg": "#0f1720" if dark else "#ffffff",
        "text": "#e5edf5" if dark else "#17202a",
        "sidebar_bg": "#111827" if dark else "#f8fafc",
        "sidebar_text": "#f8fafc" if dark else "#17202a",
        "card_bg": "#182231" if dark else "#ffffff",
        "metric_bg": "#162132" if dark else "#f8fafc",
        "input_bg": "#111827" if dark else "#ffffff",
        "border": "#29384a" if dark else "#d1d5db",
        "label": "#9fb0c1" if dark else "#475569",
        "button_bg": "#1f2937" if dark else "#ffffff",
        "button_text": "#f8fafc" if dark else "#17202a",
    }

    st.markdown(
        f"""
        <style>

        /* =========================
           APP
        ========================= */

        .stApp {{
            background-color: {colors['bg']} !important;
            color: {colors['text']} !important;
        }}

        .block-container {{
            max-width: 1500px;
            padding-top: 2rem;
        }}

        /* =========================
           HIDE EXTRAS
        ========================= */

        #MainMenu {{
            visibility: hidden;
        }}

        footer {{
            visibility: hidden;
        }}

        header[data-testid="stHeader"] {{
            background: transparent;
        }}

        /* =========================
           SIDEBAR
        ========================= */

        [data-testid="stSidebar"] {{
            background-color: {colors['sidebar_bg']} !important;
            border-right: 1px solid {colors['border']} !important;
        }}

        [data-testid="stSidebar"] * {{
            color: {colors['sidebar_text']} !important;
        }}

        /* =========================
           TEXT
        ========================= */

        h1, h2, h3, h4, h5, h6,
        p, span, label {{
            color: {colors['text']} !important;
        }}

        /* =========================
           BUTTONS
        ========================= */

        .stButton > button {{
            background-color: {colors['button_bg']} !important;
            color: {colors['button_text']} !important;
            border: 1px solid {colors['border']} !important;
            border-radius: 8px !important;
        }}

        .stDownloadButton > button {{
            background-color: {colors['button_bg']} !important;
            color: {colors['button_text']} !important;
            border: 1px solid {colors['border']} !important;
            border-radius: 8px !important;
        }}

        /* =========================
           INPUTS
        ========================= */

        input,
        textarea {{
            background-color: {colors['input_bg']} !important;
            color: {colors['text']} !important;
            border: 1px solid {colors['border']} !important;
        }}

        [data-testid="stTextInput"] input {{
            color: {colors['text']} !important;
            background-color: {colors['input_bg']} !important;
        }}

        [data-testid="stTextArea"] textarea {{
            color: {colors['text']} !important;
            background-color: {colors['input_bg']} !important;
        }}

       /* =========================
        SELECTBOXES
        ========================= */

        [data-testid="stSelectbox"] > div {{
            color: {colors['text']} !important;
        }}

        [data-testid="stSelectbox"] label {{
            color: {colors['text']} !important;
            opacity: 1 !important;
            font-weight: 600 !important;
        }}

        div[data-baseweb="select"] {{
            color: {colors['text']} !important;
        }}

        div[data-baseweb="select"] > div {{
            background-color: {colors['input_bg']} !important;
            border: 1px solid {colors['border']} !important;
        }}

        div[data-baseweb="select"] div {{
            color: {colors['text']} !important;
            opacity: 1 !important;
        }}

        div[data-baseweb="select"] input {{
            color: {colors['text']} !important;
        }}

        div[data-baseweb="select"] svg {{
            fill: {colors['text']} !important;
        }}

        ul[role="listbox"] {{
            background-color: {colors['input_bg']} !important;
        }}

        ul[role="listbox"] li {{
            color: {colors['text']} !important;
            background-color: {colors['input_bg']} !important;
        }}

        /* =========================
           METRICS
        ========================= */

        [data-testid="stMetric"] {{
            background: {colors['metric_bg']} !important;
            border: 1px solid {colors['border']} !important;
            border-radius: 8px !important;
            padding: 12px !important;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"] {{
            color: {colors['text']} !important;
        }}

        /* =========================
           DATAFRAME
        ========================= */

        [data-testid="stDataFrame"] * {{
            color: {colors['text']} !important;
        }}

        /* =========================
           FILE UPLOADER (FIXED)
        ========================= */

        [data-testid="stFileUploader"] {{
            background: {colors['card_bg']} !important;
            border: 2px dashed {colors['border']} !important;
            border-radius: 10px !important;
            padding: 10px !important;
        }}

        [data-testid="stFileUploaderDropzone"] {{
            background-color: {colors['card_bg']} !important;
            border: 2px dashed {colors['border']} !important;
        }}

        [data-testid="stFileUploader"] *,
        [data-testid="stFileUploader"] span,
        [data-testid="stFileUploader"] p,
        [data-testid="stFileUploader"] label {{
            color: {colors['text']} !important;
            opacity: 1 !important;
        }}

        [data-testid="stFileUploaderDropzoneInstructions"] * {{
            color: {colors['text']} !important;
            opacity: 1 !important;
        }}

        [data-testid="stFileUploader"] button {{
            background-color: {colors['button_bg']} !important;
            color: {colors['button_text']} !important;
            border: 1px solid {colors['border']} !important;
        }}

        [data-testid="stFileUploaderFile"] {{
            background-color: {colors['input_bg']} !important;
            color: {colors['text']} !important;
            border-radius: 6px !important;
            padding: 4px 8px !important;
        }}

        /* =========================
           EXPANDER
        ========================= */

        [data-testid="stExpander"] {{
            border: 1px solid {colors['border']} !important;
            border-radius: 8px !important;
            background: {colors['card_bg']} !important;
        }}

        /* =========================
           TABS
        ========================= */

        button[data-baseweb="tab"] {{
            color: {colors['text']} !important;
        }}

        /* =========================
           ALERTS
        ========================= */

        [data-testid="stAlert"] {{
            border-radius: 8px !important;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )