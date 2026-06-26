from fastapi import APIRouter
from fastapi.responses import JSONResponse

from services.audit_service import build_audit_report
from services.data_store import get_dataframe, get_file_id

router = APIRouter()


@router.get("/audit")
def audit(file_id: str):
    df = get_dataframe()
    if df is None or get_file_id() != file_id:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})

    return {
        "type": "audit_report",
        "file_id": file_id,
        **build_audit_report(df),
    }
