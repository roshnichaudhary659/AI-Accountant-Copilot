from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health():
    return {
        "status": "ok",
        "service": "AI Accountant Backend",
        "version": "1.0",
        "instance": "docker-backend"
    }