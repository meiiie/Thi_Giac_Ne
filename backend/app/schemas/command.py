
from pydantic import BaseModel
from typing import Dict, Any, List

class CommandResponse(BaseModel):
    status: str
    message: str = ""

class StartCommand(BaseModel):
    video_path: str

class StatsResponse(BaseModel):
    fps: float
    counts: Dict[str, int]
    status: str
    frame_idx: int

class ImageInfo(BaseModel):
    id: str
    class_name: str
    timestamp: float
    region: str
    frame: int
