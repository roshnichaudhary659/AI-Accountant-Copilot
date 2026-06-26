import os


# =========================
# 🌐 Backend Configuration
# =========================

API_URL = os.getenv("API_URL", "http://localhost:8000")

# fallback backend nodes (used in api.py retry logic)
BACKEND_URLS = [
    API_URL,
    "http://backend:8000",
    "http://host.docker.internal:8000",
    "http://localhost:8000",
]


# =========================
# 📊 App Configuration
# =========================

APP_NAME = "AI Accountant Copilot"
APP_ICON = "📊"

DEFAULT_PAGE = "Dashboard"


# =========================
# 💰 Finance Defaults
# =========================

DEFAULT_CURRENCY = "USD"
SUPPORTED_CURRENCIES = ["USD", "NPR", "INR", "EUR", "GBP"]

DEFAULT_ENTITY = "Consolidated"

DEFAULT_FISCAL_YEAR = "FY 2026"


# =========================
# 🎨 UI / Theme Config
# =========================

THEMES = ["Dark", "Light"]

DEFAULT_THEME = "Dark"


# =========================
# 📁 Upload Config
# =========================

ALLOWED_FILE_TYPES = [
    "csv",
    "xlsx",
    "xls",
    "pdf",
    "txt",
    "tsv",
]

MAX_UPLOAD_SIZE_MB = 50


# =========================
# ⏱️ API Timeouts
# =========================

API_TIMEOUT_SHORT = (3, 30)
API_TIMEOUT_LONG = (3, 120)
