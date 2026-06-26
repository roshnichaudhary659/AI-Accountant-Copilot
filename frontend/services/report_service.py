import requests
from typing import Any, Dict, Optional, List


class RouterService:
    """
    Central API router with:
    - multi-backend failover
    - unified GET/POST handling
    - consistent error management
    """

    def __init__(self, base_urls: List[str]):
        self.base_urls = [url.rstrip("/") for url in base_urls]

    # =========================
    # Core request executor
    # =========================
    def _request(self, method: str, path: str, **kwargs):
        errors = []

        for base in self.base_urls:
            url = f"{base}{path}"

            try:
                if method == "GET":
                    return requests.get(url, **kwargs)

                if method == "POST":
                    return requests.post(url, **kwargs)

            except requests.exceptions.RequestException as e:
                errors.append(f"{url} -> {str(e)}")

        raise ConnectionError(
            "All backend URLs failed:\n" + "\n".join(errors)
        )

    # =========================
    # GET wrapper
    # =========================
    def get(self, path: str, **kwargs):
        return self._request("GET", path, **kwargs)

    # =========================
    # POST wrapper
    # =========================
    def post(self, path: str, **kwargs):
        return self._request("POST", path, **kwargs)

    # =========================
    # Upload file
    # =========================
    def upload_file(self, file):
        return self.post(
            "/upload",
            files={
                "file": (
                    file.name,
                    file.getvalue(),
                    file.type or "application/octet-stream",
                )
            },
            timeout=(5, 120),
        )

    # =========================
    # Dashboard
    # =========================
    def get_dashboard(self, file_id: str):
        return self.get(
            "/dashboard",
            params={"file_id": file_id},
            timeout=(5, 120),
        )

    # =========================
    # Cleaning profile
    # =========================
    def get_cleaning_profile(self, file_id: str):
        return self.get(
            "/cleaning/profile",
            params={"file_id": file_id},
            timeout=(5, 60),
        )

    # =========================
    # Apply cleaning
    # =========================
    def apply_cleaning(self, file_id: str, actions: list):
        return self.post(
            "/cleaning/apply",
            json={
                "file_id": file_id,
                "actions": actions,
            },
            timeout=(5, 120),
        )

    # =========================
    # Accounting analytics
    # =========================
    def get_accounting_analytics(self, file_id: str):
        return self.get(
            "/analytics",
            params={"file_id": file_id},
            timeout=(5, 120),
        )

    # =========================
    # Audit report
    # =========================
    def get_audit_report(self, file_id: str):
        return self.get(
            "/audit",
            params={"file_id": file_id},
            timeout=(5, 120),
        )

    # =========================
    # Chat / AI accountant
    # =========================
    def chat(self, file_id: str, question: str):
        return self.post(
            "/chat",
            json={
                "file_id": file_id,
                "question": question,
            },
            timeout=(5, 120),
        )

    # =========================
    # Reports
    # =========================
    def generate_report(self, file_id: str, report_type: str, fmt: str):
        return self.post(
            "/reports/generate",
            json={
                "file_id": file_id,
                "report_type": report_type,
                "format": fmt,
            },
            timeout=(5, 120),
        )