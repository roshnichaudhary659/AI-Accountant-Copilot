from fastapi import APIRouter, HTTPException, UploadFile, File
from io import BytesIO
import os
import uuid

import numpy as np
import pandas as pd

from services.data_cleaning import preview_records
from services.data_store import set_dataframe

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".pdf", ".txt", ".tsv"}


def make_unique_columns(columns):
    seen = {}
    unique_columns = []
    for column in columns:
        base = str(column).strip() or "column"
        count = seen.get(base, 0)
        unique_columns.append(base if count == 0 else f"{base}_{count + 1}")
        seen[base] = count + 1
    return unique_columns


def detect_file_category(filename: str):
    name = filename.lower()
    if any(keyword in name for keyword in ["bank", "statement"]):
        return "Bank Statement"
    if any(keyword in name for keyword in ["ledger", "gl"]):
        return "Ledger Export"
    if any(keyword in name for keyword in ["trial", "balance", "tb"]):
        return "Trial Balance Export"
    if any(keyword in name for keyword in ["invoice", "bill", "ap", "ar"]):
        return "Accounting Software Export"
    if any(keyword in name for keyword in ["income", "balance", "cashflow", "financial"]):
        return "Financial Statement"
    if name.endswith(".pdf"):
        return "PDF Document"
    if name.endswith((".xlsx", ".xls")):
        return "Excel Spreadsheet"
    if name.endswith((".csv", ".tsv", ".txt")):
        return "Delimited Text"
    return "Financial Data File"


def parse_txt(content: bytes, filename: str):
    text = content.decode("utf-8", errors="replace")
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        raise HTTPException(status_code=400, detail="Text file is empty")

    delimiter = "\t" if filename.lower().endswith(".tsv") else ","
    if all(delimiter in line for line in lines[:5]):
        from io import StringIO
        return pd.read_csv(StringIO(text), sep=delimiter)

    rows = []
    for line_number, line in enumerate(lines, start=1):
        rows.append({"line": line_number, "text": line.strip()})
    return pd.DataFrame(rows)


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file was uploaded")

    extension = os.path.splitext(file.filename.lower())[1]
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Supported formats: CSV, Excel, PDF, TXT, TSV, bank statements, ledger exports",
        )

    file_id = str(uuid.uuid4())
    safe_filename = os.path.basename(file.filename)
    path = os.path.join(UPLOAD_DIR, f"{file_id}_{safe_filename}")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    with open(path, "wb") as f:
        f.write(content)

    try:
        if extension == ".csv":
            df = pd.read_csv(path)
        elif extension in {".xlsx", ".xls"}:
            df = pd.read_excel(path)
        elif extension in {".txt", ".tsv"}:
            df = parse_txt(content, file.filename)
        else:
            try:
                from pypdf import PdfReader
            except ImportError:
                raise HTTPException(status_code=500, detail="PDF support is not installed")

            reader = PdfReader(BytesIO(content))
            rows = []
            for page_number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                for line_number, line in enumerate(text.splitlines(), start=1):
                    cleaned = line.strip()
                    if cleaned:
                        rows.append({"page": page_number, "line": line_number, "text": cleaned})
            if not rows:
                raise HTTPException(status_code=400, detail="PDF did not contain extractable text")
            df = pd.DataFrame(rows)
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="Uploaded file has no data")
    except pd.errors.ParserError as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse file: {exc}")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Could not read file: {exc}")

    df.columns = make_unique_columns(df.columns)
    df = df.replace([np.inf, -np.inf], np.nan)
    file_category = detect_file_category(file.filename)
    set_dataframe(df, file_id, file.filename, file_type=file_category)

    numeric_columns = list(df.select_dtypes(include="number").columns)
    text_columns = list(df.select_dtypes(include=["object", "string"]).columns)

    return {
        "type": "upload",
        "file_id": file_id,
        "result": {
            "file_id": file_id,
            "file_name": file.filename,
            "file_type": file_category,
            "extension": extension,
            "columns": list(df.columns),
            "rows": len(df),
            "numeric_columns": len(numeric_columns),
            "text_columns": len(text_columns),
            "preview": preview_records(df, limit=10),
            "summary": f"Loaded {len(df):,} rows and {len(df.columns)} columns from {file_category}.",
        },
    }
