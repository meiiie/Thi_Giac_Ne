
import os
from pydantic_settings import BaseSettings
from typing import List, Dict, Any, Optional
import yaml
from pathlib import Path

class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Traffic Counting AI"
    
    # Model Defaults
    MODEL_PATH: str = "models/yolo11n.pt"
    CONF_THRESHOLD: float = 0.5
    IOU_THRESHOLD: float = 0.45
    
    # Tracking Defaults
    TRACK_MAX_AGE: int = 30
    TRACK_MIN_HITS: int = 3
    TRACK_IOU_THRESHOLD: float = 0.3
    
    # Counting
    COUNTING_CLASSES: List[int] = [2, 3, 5, 7] # car, motorcycle, bus, truck (COCO)
    
    # Frontend
    CORS_ORIGINS: List[str] = ["*"]
    
    class Config:
        case_sensitive = True

settings = Settings()

def load_yaml_config(config_path: str) -> Dict[str, Any]:
    """Legacy YAML loader for backward compatibility or complex ROI configs."""
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return {}
