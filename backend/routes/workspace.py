from fastapi import APIRouter
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from services.data_store import get_dataframe, get_file_id, get_file_name
from services.workspace_service import (
    build_activity_log,
    build_clients,
    build_document,
    build_forecasting,
    build_tax_compliance,
)

router = APIRouter()


class DocumentRequest(BaseModel):
    file_id: str
    document_type: str
    format: str = "pdf"


def current_dataframe(file_id: str):
    df = get_dataframe()
    if df is None or get_file_id() != file_id:
        return None
    return df


@router.get("/tax")
def tax_compliance(file_id: str):
    df = current_dataframe(file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})
    return {"type": "tax_compliance", "file_id": file_id, **build_tax_compliance(df)}


@router.get("/forecasting")
def forecasting(file_id: str):
    df = current_dataframe(file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})
    return {"type": "forecasting", "file_id": file_id, **build_forecasting(df)}


@router.get("/clients")
def clients(file_id: str):
    df = current_dataframe(file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})
    return {"type": "clients", "file_id": file_id, **build_clients(df)}


@router.get("/activity")
def activity(file_id: str):
    df = current_dataframe(file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})
    return {
        "type": "activity",
        "file_id": file_id,
        "activities": build_activity_log(df, get_file_name() or "uploaded file"),
    }


@router.post("/documents/generate")
def generate_document(req: DocumentRequest):
    df = current_dataframe(req.file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})

    content, media_type, extension = build_document(df, req.document_type, req.format.lower())
    filename = f"{req.document_type.replace(' ', '_')}.{extension}"
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
