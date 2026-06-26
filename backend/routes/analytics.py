from fastapi import APIRouter
from fastapi.responses import JSONResponse

from services.accounting_analytics import build_accounting_analytics
from services.data_store import get_dataframe, get_file_id

router = APIRouter()


@router.get("/analytics")
def analytics(file_id: str):
    df = get_dataframe()
    if df is None or get_file_id() != file_id:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})

    return {
        "type": "accounting_analytics",
        "file_id": file_id,
        **build_accounting_analytics(df),
    }
