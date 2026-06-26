from core.api import get, read_json


def fetch_audit(file_id: str):
    res = get("/audit", params={"file_id": file_id})
    return read_json(res)