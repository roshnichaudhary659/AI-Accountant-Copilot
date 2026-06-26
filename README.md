# AI Accountant Copilot

AI Accountant Copilot is a Python-based data analysis and accounting assistant with a FastAPI backend and Streamlit frontend. It supports file uploads, dashboards, reporting, audit workflows, analytics, data cleaning, and chat-assisted analysis.

## Project Structure

```text
backend/    FastAPI application, routes, services, agents, and tools
frontend/   Streamlit application, pages, components, and API clients
docker/     Docker-related project files
uploads/    Local uploaded files generated at runtime
```

## Requirements

- Python 3.11+
- Docker and Docker Compose, optional but recommended
- Ollama, if using local LLM features

## Environment Variables

Create a `.env` file in the project root for backend configuration:

```env
OLLAMA_URL=http://host.docker.internal:11434
OLLAMA_MODEL=qwen2.5:3b
```

For local non-Docker frontend runs, the frontend defaults to `http://localhost:8000`. You can override it with:

```env
API_URL=http://localhost:8000
```

## Run With Docker

```bash
docker compose up --build
```

Then open:

- Frontend: `http://localhost:8501`
- Backend health check: `http://localhost:8000/health`

## Run Locally

Install backend dependencies:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

In a second terminal, install frontend dependencies:

```bash
cd frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

## Notes

- Runtime uploads, logs, virtual environments, caches, and local secrets are ignored by Git.
- Ensure the backend is running before starting the frontend.
- If using AI features locally, verify that Ollama is running and the configured model has been downloaded.
