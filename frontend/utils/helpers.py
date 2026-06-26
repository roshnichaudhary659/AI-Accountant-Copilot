from typing import Any, Dict, List, Optional


# =========================
# Safe dictionary access
# =========================
def safe_get(data: Dict, *keys, default=None):
    """
    Try multiple keys in a dict safely.
    Example: safe_get(metrics, "Revenue", "revenue", default=0)
    """
    for key in keys:
        if isinstance(data, dict) and key in data and data[key] is not None:
            return data[key]
    return default


# =========================
# Extract list safely
# =========================
def safe_list(data: Dict, key: str) -> List:
    if not isinstance(data, dict):
        return []
    value = data.get(key, [])
    return value if isinstance(value, list) else []


# =========================
# Format currency
# =========================
def format_currency(value: Any, symbol: str = "$") -> str:
    try:
        return f"{symbol}{float(value):,.2f}"
    except (TypeError, ValueError):
        return f"{symbol}0.00"


# =========================
# Format large numbers (K, M, B)
# =========================
def format_compact_number(value: Any) -> str:
    try:
        value = float(value)

        if abs(value) >= 1_000_000_000:
            return f"{value/1_000_000_000:.2f}B"
        elif abs(value) >= 1_000_000:
            return f"{value/1_000_000:.2f}M"
        elif abs(value) >= 1_000:
            return f"{value/1_000:.2f}K"
        else:
            return str(round(value, 2))

    except (TypeError, ValueError):
        return "0"


# =========================
# Parse Plotly JSON safely
# =========================
def safe_parse_plotly(json_str: str):
    """
    Prevents app crash if backend sends invalid figure JSON
    """
    try:
        import plotly.io as pio
        return pio.from_json(json_str)
    except Exception:
        return None


# =========================
# Session state getter
# =========================
def get_session(key: str, default=None):
    import streamlit as st
    return st.session_state.get(key, default)


# =========================
# Session state setter safe
# =========================
def set_session(key: str, value: Any):
    import streamlit as st
    st.session_state[key] = value


# =========================
# Normalize API response
# =========================
def extract_result(response: Dict):
    """
    Standardizes backend responses:
    {
        "result": ...,
        "type": "table|text|chart"
    }
    """
    if not isinstance(response, dict):
        return None, "text"

    return response.get("result"), response.get("type", "text")


# =========================
# Boolean safe parser
# =========================
def to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ("true", "1", "yes", "y")
    return False