from fastapi import APIRouter

router = APIRouter()

@router.get("/healthz")
def healthz():
    """Return a simple health status."""
    return {"status": "ok"}
