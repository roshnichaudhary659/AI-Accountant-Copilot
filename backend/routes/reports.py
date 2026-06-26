from fastapi import APIRouter
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from services.accounting_analytics import build_accounting_analytics
from services.audit_service import build_audit_report
from services.data_store import get_dataframe, get_file_id
from services.report_service import build_csv_export, build_excel_report

router = APIRouter()


class ReportRequest(BaseModel):
    file_id: str
    report_type: str = "Financial Summary Report"
    format: str = "excel"


@router.post("/reports/generate")
def generate_report(req: ReportRequest):
    df = get_dataframe()
    if df is None or get_file_id() != req.file_id:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})

    analytics = build_accounting_analytics(df)
    audit = build_audit_report(df)

    if req.format.lower() == "csv":
        content = build_csv_export(df)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{req.report_type.replace(" ", "_")}.csv"'},
        )

    content = build_excel_report(df, analytics, audit, req.report_type)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{req.report_type.replace(" ", "_")}.xlsx"'},
    )
