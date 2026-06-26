from core.api import get, read_json


def fetch_analytics(file_id: str):
    res = get("/analytics", params={"file_id": file_id})
    return read_json(res)