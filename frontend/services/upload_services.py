from core.api import post


def upload_file_to_backend(file):
    try:
        res = post(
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

        if res.status_code != 200:
            error_detail = res.json().get("detail", res.text) if res.headers.get("content-type") == "application/json" else res.text
            return {
                "file_id": None,
                "result": {},
                "summary": f"Upload failed: {error_detail}",
            }
        
        return res.json()

    except Exception as e:
        return {
            "file_id": None,
            "result": {},
            "summary": f"Upload failed: {str(e)}",
        }
