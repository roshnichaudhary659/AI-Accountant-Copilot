from core.api import get, post, read_json


def fetch_tax_compliance(file_id: str):
    return read_json(get("/tax", params={"file_id": file_id}, timeout=(5, 120)))


def fetch_forecasting(file_id: str):
    return read_json(get("/forecasting", params={"file_id": file_id}, timeout=(5, 120)))


def fetch_clients(file_id: str):
    return read_json(get("/clients", params={"file_id": file_id}, timeout=(5, 120)))


def fetch_activity(file_id: str):
    return read_json(get("/activity", params={"file_id": file_id}, timeout=(5, 120)))


def generate_document(file_id: str, document_type: str, fmt: str):
    return post(
        "/documents/generate",
        json={"file_id": file_id, "document_type": document_type, "format": fmt},
        timeout=(5, 120),
    )
