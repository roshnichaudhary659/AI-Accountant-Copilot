from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from agents.analyst_agent import ask_agent
from services.data_store import get_dataframe, get_file_id, get_file_name

router = APIRouter()


class ChatRequest(BaseModel):
    file_id: str
    question: str


@router.post("/chat")
def chat(req: ChatRequest):

    try:
        df = get_dataframe()

        if df is None or get_file_id() != req.file_id:
            return JSONResponse(
                status_code=404,
                content={
                    "type": "error",
                    "result": "Uploaded file was not found. Please upload the CSV again."
                }
            )

        metadata = {"columns": list(df.columns)}
        result = ask_agent(metadata, req.question, df, get_file_name() or "uploaded file")

        if isinstance(result, dict) and "type" in result and "result" in result:
            return JSONResponse(result)

        return JSONResponse({"type": "text", "result": str(result)})

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "type": "error",
                "result": str(e)
            }
        )
