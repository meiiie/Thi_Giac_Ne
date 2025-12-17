"""
Runtime Settings Management
Allows dynamic adjustment of detection/tracking parameters
"""
from pydantic import BaseModel, Field
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class DetectionSettings(BaseModel):
    """Detection parameters"""
    conf_threshold: float = Field(0.48, ge=0.1, le=1.0, description="Confidence threshold")
    iou_threshold: float = Field(0.45, ge=0.1, le=1.0, description="IoU threshold for NMS")


class TrackingSettings(BaseModel):
    """Tracking parameters"""
    max_age: int = Field(60, ge=1, le=120, description="Max frames to keep track without detection")
    min_hits: int = Field(3, ge=1, le=10, description="Min detections to confirm track")
    iou_threshold: float = Field(0.1, ge=0.05, le=1.0, description="IoU threshold for tracking")


class SettingsManager:
    """
    Singleton to manage runtime settings.
    Allows hot-reload without restarting backend.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_defaults()
        return cls._instance
    
    def _init_defaults(self):
        self.detection = DetectionSettings()
        self.tracking = TrackingSettings()
        logger.info("Settings manager initialized with defaults")
    
    def update_detection(self, settings: Dict[str, Any]) -> DetectionSettings:
        """Update detection settings"""
        for key, value in settings.items():
            if hasattr(self.detection, key):
                setattr(self.detection, key, value)
        logger.info(f"Detection settings updated: {self.detection}")
        return self.detection
    
    def update_tracking(self, settings: Dict[str, Any]) -> TrackingSettings:
        """Update tracking settings"""
        for key, value in settings.items():
            if hasattr(self.tracking, key):
                setattr(self.tracking, key, value)
        logger.info(f"Tracking settings updated: {self.tracking}")
        return self.tracking
    
    def get_all(self) -> Dict[str, Any]:
        """Get all current settings"""
        return {
            "detection": self.detection.model_dump(),
            "tracking": self.tracking.model_dump()
        }
    
    def reset(self):
        """Reset to defaults"""
        self._init_defaults()


# Global singleton
settings_manager = SettingsManager()
