from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from services.data_store import get_dataframe, get_file_id, get_original_dataframe, update_dataframe, reset_to_original
from services.data_cleaning import apply_cleaning, detect_issues, preview_records

router = APIRouter()


class CleanRequest(BaseModel):
    file_id: str
    actions: list[str]


def validate_file(file_id: str):
    df = get_dataframe()
    if df is None or get_file_id() != file_id:
        return None
    return df


@router.get("/cleaning/profile")
def cleaning_profile(file_id: str):
    df = validate_file(file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})

    original = get_original_dataframe()
    profile = detect_issues(df)
    original_profile = detect_issues(original) if original is not None else profile

    return {
        "type": "cleaning_profile",
        "file_id": file_id,
        "current": profile,
        "original": original_profile,
        "preview_original": preview_records(original if original is not None else df),
        "preview_current": preview_records(df),
        "is_cleaned": original is not None and len(original) != len(df),
    }


@router.post("/cleaning/apply")
def cleaning_apply(req: CleanRequest):
    df = validate_file(req.file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found. Please upload again."})

    if "reset" in req.actions:
        reset_to_original()
        df = get_dataframe()
        profile = detect_issues(df)
        return {
            "type": "cleaning_result",
            "applied": ["Reset to original uploaded dataset"],
            "profile": profile,
            "preview": preview_records(df),
        }

    cleaned, applied, profile = apply_cleaning(df, req.actions)
    update_dataframe(cleaned)

    return {
        "type": "cleaning_result",
        "applied": applied,
        "profile": profile,
        "preview": preview_records(cleaned),
    }


@router.get("/cleaning/download")
def cleaning_download(file_id: str, format: str = "csv"):
    df = validate_file(file_id)
    if df is None:
        return JSONResponse(status_code=404, content={"type": "error", "result": "File not found."})

    from fastapi.responses import Response
    from services.report_service import build_csv_export

    content = build_csv_export(df)
    filename = f"cleaned_{file_id[:8]}.csv"
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
