"""
Control API Endpoints for Video Processing
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from backend.app.schemas.command import StartCommand, CommandResponse
from backend.app.services.engine import engine
import os
import cv2
import io

router = APIRouter()


@router.post("/preview")
def get_video_preview(cmd: StartCommand):
    """
    Get first frame of video as JPEG for preview display.
    Called when user imports a video before starting processing.
    """
    if not os.path.exists(cmd.video_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    
    frame = engine.get_preview(cmd.video_path)
    if frame is None:
        raise HTTPException(status_code=500, detail="Failed to read video")
    
    # Encode frame as JPEG
    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return StreamingResponse(
        io.BytesIO(buffer.tobytes()), 
        media_type="image/jpeg"
    )


@router.post("/start", response_model=CommandResponse)
def start_processing(cmd: StartCommand):
    """Start video processing with tracking."""
    if not os.path.exists(cmd.video_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    engine.start(cmd.video_path)
    return CommandResponse(status="started")


@router.post("/stop", response_model=CommandResponse)
def stop_processing():
    """Stop video processing."""
    engine.stop()
    return CommandResponse(status="stopped")


@router.post("/pause", response_model=CommandResponse)
def pause_processing():
    """Pause video processing."""
    engine.pause()
    return CommandResponse(status="paused")


@router.post("/resume", response_model=CommandResponse)
def resume_processing():
    """Resume video processing."""
    engine.resume()
    return CommandResponse(status="resumed")
