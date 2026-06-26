from core.api import get, read_json


def fetch_dashboard(file_id: str):
    try:
        res = get("/dashboard", params={"file_id": file_id}, timeout=(5, 120))
        return read_json(res)

    except Exception as e:
        return {
            "executive_charts": {},
            "error": str(e),
        }
