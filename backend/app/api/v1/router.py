
from fastapi import APIRouter
from backend.app.api.v1.endpoints import control, stats, video, settings, counting_line

api_router = APIRouter()
api_router.include_router(control.router, tags=["control"])
api_router.include_router(stats.router, tags=["stats"])
api_router.include_router(video.router, tags=["video"])
api_router.include_router(settings.router, tags=["settings"])
api_router.include_router(counting_line.router, tags=["counting_line"])

