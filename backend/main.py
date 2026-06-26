from fastapi import FastAPI
from routes.upload import router as upload_router
from routes.chat import router as chat_router
from routes.dashboard import router as dashboard_router
from routes.accounting import router as accounting_router
from routes.cleaning import router as cleaning_router
from routes.analytics import router as analytics_router
from routes.audit import router as audit_router
from routes.reports import router as reports_router
from routes.workspace import router as workspace_router

app = FastAPI(title="AI Accountant Copilot")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(dashboard_router)
app.include_router(accounting_router)
app.include_router(cleaning_router)
app.include_router(analytics_router)
app.include_router(audit_router)
app.include_router(reports_router)
app.include_router(workspace_router)
