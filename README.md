# AI Data Analyst

AI Data Analyst is a dataset-driven financial-analysis workspace, presented in the application as **AI Accountant Copilot**. Upload accounting data or financial documents, then explore dashboards, analytics, audit checks, forecasts, reports, and an AI chat assistant from one Streamlit interface.

The project has a FastAPI backend for file processing and financial calculations, and a Streamlit frontend for the workspace UI. Local AI responses are powered by Ollama when it is available; core, rule-based calculations continue to work without it.

## What it can do

- Upload CSV, Excel (`.xlsx`, `.xls`), PDF, TXT, and TSV files.
- Build a financial dashboard with data-quality metrics, financial KPIs, risk signals, recommendations, and Plotly charts when matching columns are available.
- Clean uploaded data: remove duplicates, fill missing values, standardize dates, fix formatting, convert types, reset to the original dataset, and download cleaned CSV data.
- Analyze revenue, expenses, profit, variance, ratios, budget-versus-actual data, and financial statements.
- Run audit and risk checks, including duplicate payments, high-value and unusual transactions, suspicious/weekend transactions, missing descriptions, and fraud/risk summaries.
- Ask the AI Accountant questions about the loaded dataset. It supports summaries, revenue/expense/profit trends, forecasts, P&L, trial balance, balance sheet, cash flow, KPIs, variance analysis, CFO reports, and audit-related queries.
- Generate downloadable Excel/CSV reports and data-driven documents in PDF, Word, Excel, or text formats.
- Provide workspace views for tax/compliance, forecasting and budgeting, clients, activity logs, visualizations, and settings.

## Architecture

```text
frontend/  Streamlit workspace, pages, UI components, and backend API clients
backend/   FastAPI routes, data services, analytics, agents, reports, and tools
uploads/   Runtime directory for uploaded files (created/used by the backend)
```

The backend holds the current uploaded dataset in process memory. It is intended for a single active workspace and data is lost when the backend restarts; it is not yet a multi-user or persistent storage design.

## Prerequisites

- Python 3.11 or newer
- Docker Desktop and Docker Compose (optional)
- [Ollama](https://ollama.com/) and a local model (optional, for conversational AI responses)

## Configure environment variables

Copy `.env.example` to `.env` and adjust the Ollama settings if needed:

```env
OLLAMA_URL=http://host.docker.internal:11434
OLLAMA_MODEL=qwen2.5:3b
```

For a local, non-Docker backend, `OLLAMA_URL=http://localhost:11434` is usually appropriate. The frontend uses `http://localhost:8000` by default; set `API_URL` if the backend is hosted elsewhere.

To use Ollama, install/download the configured model before starting the app:

```bash
ollama pull qwen2.5:3b
ollama serve
```

If Ollama is unavailable, the chat assistant falls back to basic dataset summaries for supported questions.

## Run locally

Start the backend in one terminal:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Start the frontend in a second terminal:

```powershell
cd frontend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the workspace at `http://localhost:8501`. The FastAPI health check is available at `http://localhost:8000/health`, and interactive API documentation is at `http://localhost:8000/docs`.

## Run with Docker

Ensure `.env` is present, then run:

```bash
docker compose up --build
```

Open `http://localhost:8501`. The frontend connects to the backend container at `http://backend:8000`; the backend uses `host.docker.internal` to reach an Ollama service running on the host.

## Main API routes

| Route | Purpose |
| --- | --- |
| `POST /upload` | Upload and parse a supported document or dataset. |
| `GET /dashboard` | Return dashboard metrics, financial profile, risk signals, charts, and recommendations. |
| `POST /chat` | Submit an AI Accountant question for the current dataset. |
| `GET /analytics` | Return accounting analytics, KPIs, ratios, and insights. |
| `GET /audit` | Run audit findings, reconciliation, and risk checks. |
| `GET /cleaning/profile` / `POST /cleaning/apply` | Inspect and apply data-cleaning actions. |
| `POST /reports/generate` | Create an Excel or CSV report. |
| `GET /tax`, `GET /forecasting`, `GET /clients`, `GET /activity` | Load workspace-specific analysis. |
| `POST /documents/generate` | Generate a downloadable document. |

Most dataset-specific routes require the `file_id` returned by `POST /upload`.

## Notes

- Column detection is heuristic: financial features are most useful when column names clearly identify dates, revenue/sales, expenses/costs, profit, cash, debit/credit, customers, products, or regions.
- Uploaded files are written to `uploads/` at runtime and are excluded from version control.
- This application supports analysis and draft reporting; validate results, accounting classifications, tax positions, and compliance decisions before operational use.
