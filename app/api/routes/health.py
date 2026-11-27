from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CareerPilot AI",
        "version": "1.0.0"
    }