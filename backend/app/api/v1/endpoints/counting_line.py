"""
Counting Line API Endpoints
Allows dynamic configuration of counting line coordinates
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Tuple
from backend.app.services.engine import engine

router = APIRouter()


class CountingLineRequest(BaseModel):
    """Request model for setting counting line"""
    points: List[List[int]]  # [[x1, y1], [x2, y2]]


class CountingLineResponse(BaseModel):
    """Response model for counting line"""
    points: List[List[int]]
    is_custom: bool


@router.get("/counting-line", response_model=CountingLineResponse)
def get_counting_line():
    """Get current counting line coordinates"""
    points = engine.get_counting_line()
    return CountingLineResponse(
        points=points,
        is_custom=engine.custom_line is not None
    )


@router.put("/counting-line", response_model=CountingLineResponse)
def set_counting_line(request: CountingLineRequest):
    """Set custom counting line coordinates"""
    engine.set_counting_line(request.points)
    return CountingLineResponse(
        points=request.points,
        is_custom=True
    )


@router.delete("/counting-line")
def clear_counting_line():
    """Clear custom counting line, revert to default"""
    engine.clear_counting_line()
    return {"status": "cleared", "message": "Reverted to default counting line"}
