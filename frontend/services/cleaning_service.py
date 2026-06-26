from core.api import get, post, read_json


def fetch_cleaning_profile(file_id: str):
    res = get("/cleaning/profile", params={"file_id": file_id})
    return read_json(res)


def apply_cleaning_actions(file_id: str, actions: list):
    res = post(
        "/cleaning/apply",
        json={
            "file_id": file_id,
            "actions": actions,
        },
    )
    return read_json(res)