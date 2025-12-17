
from fastapi import APIRouter
from backend.app.services.engine import engine
from backend.app.schemas.command import StatsResponse

router = APIRouter()

@router.get("/stats", response_model=StatsResponse)
def get_stats():
    return engine.latest_stats
