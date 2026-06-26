from core.api import post, read_json


def ask_accountant(file_id: str, question: str):
    """
    Sends chat request to backend AI accountant endpoint
    """

    res = post(
        "/chat",
        json={
            "file_id": file_id,
            "question": question,
        },
    )

    return read_json(res)