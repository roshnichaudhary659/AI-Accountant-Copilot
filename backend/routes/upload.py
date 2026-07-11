from io import BytesIO, StringIO
import os
from pathlib import Path
from uuid import uuid4
from pypdf import PdfReader

import numpy as np
import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile

from services.data_cleaning import preview_records
from services.data_store import set_dataframe
from typing import Iterable, List

router = APIRouter(
    prefix="",
    tags=["File Upload"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


SUPPORTED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls",
    ".pdf",
    ".txt",
    ".tsv",
}


def make_unique_columns(columns: Iterable) -> List[str]:
    """
    Ensure all column names are unique while preserving their order.

    Duplicate column names are suffixed with an incrementing number.

    Example:
        ["Amount", "Amount", "Date", "Amount"]
        -> ["Amount", "Amount_2", "Date", "Amount_3"]
    """

    seen = {}
    unique_columns = []

    for column in columns:
        name = str(column).strip() or "column"

        if name not in seen:
            seen[name] = 1
            unique_columns.append(name)
        else:
            seen[name] += 1
            unique_columns.append(f"{name}_{seen[name]}")

    return unique_columns
def detect_file_category(filename: str) -> str:
    """
    Detect the category of the uploaded file based on its name.
    """

    name = filename.lower()

    category_keywords = {
        "Bank Statement": ["bank", "statement"],
        "Ledger Export": ["ledger", "gl"],
        "Trial Balance Export": ["trial", "balance", "tb"],
        "Accounting Software Export": ["invoice", "bill", "ap", "ar"],
        "Financial Statement": ["income", "balance", "cashflow", "financial"],
    }

    for category, keywords in category_keywords.items():
        if any(keyword in name for keyword in keywords):
            return category

    if name.endswith(".pdf"):
        return "PDF Document"

    if name.endswith((".xlsx", ".xls")):
        return "Excel Spreadsheet"

    if name.endswith((".csv", ".tsv", ".txt")):
        return "Delimited Text"

    return "Financial Data File"


def parse_txt(content: bytes, filename: str) -> pd.DataFrame:
    """
    Parse TXT or TSV files into a DataFrame.
    """

    text = content.decode("utf-8", errors="replace")
    lines = [line for line in text.splitlines() if line.strip()]

    if not lines:
        raise HTTPException(status_code=400, detail="Text file is empty")

    delimiter = "\t" if filename.lower().endswith(".tsv") else ","

    if all(delimiter in line for line in lines[:5]):
        return pd.read_csv(StringIO(text), sep=delimiter)

    return pd.DataFrame(
        {
            "line": range(1, len(lines) + 1),
            "text": [line.strip() for line in lines],
        }
    )


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    """
    Upload and process supported financial documents.
    """

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file was uploaded",
        )

    extension = os.path.splitext(file.filename.lower())[1]

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Supported formats: CSV, Excel, PDF, TXT, TSV, "
                "bank statements, ledger exports"
            ),
        )

    file_id = str(uuid4())
    safe_filename = os.path.basename(file.filename)
    path = os.path.join(UPLOAD_DIR, f"{file_id}_{safe_filename}")

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    try:
        with open(path, "wb") as uploaded_file:
            uploaded_file.write(content)
    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to save uploaded file: {exc}",
        )

    try:

        if extension == ".csv":
            df = pd.read_csv(path)

        elif extension in {".xlsx", ".xls"}:
            df = pd.read_excel(path)

        elif extension in {".txt", ".tsv"}:
            df = parse_txt(content, file.filename)

        elif extension == ".pdf":
            reader = PdfReader(BytesIO(content))

            rows = []

            for page_number, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""

                for line_number, line in enumerate(page_text.splitlines(), start=1):
                    cleaned = line.strip()

                    if cleaned:
                        rows.append(
                            {
                                "page": page_number,
                                "line": line_number,
                                "text": cleaned,
                            }
                        )

            if not rows:
                raise HTTPException(
                    status_code=400,
                    detail="PDF did not contain extractable text",
                )

            df = pd.DataFrame(rows)
            reader = PdfReader(BytesIO(content))

            rows = []

            for page_number, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""

                for line_number, line in enumerate(page_text.splitlines(), start=1):
                    cleaned = line.strip()

                    if cleaned:
                        rows.append(
                            {
                                "page": page_number,
                                "line": line_number,
                                "text": cleaned,
                            }
                        )

            if not rows:
                raise HTTPException(
                    status_code=400,
                    detail="PDF did not contain extractable text",
                )

            df = pd.DataFrame(rows)

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file format",
            )

    except pd.errors.EmptyDataError:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file has no data",
        )

    except pd.errors.ParserError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not parse file: {exc}",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read file: {exc}",
        )

    df.columns = make_unique_columns(df.columns)
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    file_category = detect_file_category(file.filename)

    set_dataframe(
        df,
        file_id,
        file.filename,
        file_type=file_category,
    )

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
            "summary": (
                f"Loaded {len(df):,} rows and "
                f"{len(df.columns)} columns from {file_category}."
            ),
        },
    }