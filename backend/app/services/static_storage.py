"""
Static Image Detection Storage
Separate from video detections for easy organization
"""
import logging
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
import numpy as np
import time

logger = logging.getLogger(__name__)


@dataclass
class StaticImageResult:
    """Result from static image detection"""
    image_id: str
    original_image: np.ndarray
    annotated_image: np.ndarray
    detections: List[Dict[str, Any]]
    timestamp: float
    source_filename: str
    vehicle_crops: List[Dict[str, Any]]  # Cropped vehicle images with metadata


class StaticImageStorage:
    """
    Storage for static image detection results.
    Separate from video captures.
    """
    MAX_RESULTS = 100
    
    def __init__(self):
        self.results: List[StaticImageResult] = []
        self._next_id = 1
        logger.info("Static image storage initialized")
    
    def save_result(
        self, 
        original: np.ndarray, 
        annotated: np.ndarray,
        detections: List[Dict],
        source_filename: str,
        vehicle_crops: List[Dict]
    ) -> str:
        """Save detection result"""
        # Enforce limit
        while len(self.results) >= self.MAX_RESULTS:
            self.results.pop(0)
        
        image_id = f"static_{self._next_id:05d}"
        self._next_id += 1
        
        result = StaticImageResult(
            image_id=image_id,
            original_image=original.copy(),
            annotated_image=annotated.copy(),
            detections=detections,
            timestamp=time.time(),
            source_filename=source_filename,
            vehicle_crops=vehicle_crops
        )
        
        self.results.append(result)
        logger.info(f"Saved static detection: {image_id} with {len(detections)} vehicles")
        return image_id
    
    def get_all(self) -> List[Dict]:
        """Get all results metadata (without image data)"""
        return [
            {
                "id": r.image_id,
                "filename": r.source_filename,
                "timestamp": r.timestamp,
                "vehicle_count": len(r.detections),
                "detections": r.detections
            }
            for r in reversed(self.results)  # Newest first
        ]
    
    def get_by_id(self, image_id: str) -> Optional[StaticImageResult]:
        """Get specific result by ID"""
        for r in self.results:
            if r.image_id == image_id:
                return r
        return None
    
    def get_crop(self, image_id: str, crop_idx: int) -> Optional[np.ndarray]:
        """Get specific vehicle crop"""
        result = self.get_by_id(image_id)
        if result and 0 <= crop_idx < len(result.vehicle_crops):
            return result.vehicle_crops[crop_idx].get('image')
        return None
    
    def clear(self):
        """Clear all results"""
        self.results.clear()
        self._next_id = 1


# Global singleton
static_storage = StaticImageStorage()
