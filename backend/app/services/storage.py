
import logging
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
import numpy as np
import time
from collections import defaultdict
import io
import zipfile
import csv
import cv2

logger = logging.getLogger(__name__)

@dataclass
class VehicleImage:
    image_id: str
    image_data: np.ndarray
    timestamp: float
    track_id: int
    class_name: str
    class_id: int
    region_name: str
    confidence: float
    bbox: List[int]
    frame_number: int

class VehicleImageStorage:
    SOFT_LIMIT = 1000
    HARD_LIMIT = 2000
    
    def __init__(self):
        self.images: List[VehicleImage] = []
        self.image_counter: Dict[str, int] = defaultdict(int)
        self._next_id = 1
    
    def save_image(self, image: np.ndarray, metadata: Dict[str, Any]) -> str:
        if len(self.images) >= self.HARD_LIMIT:
            # Drop oldest if full? Or error. For now loop buffer.
            # self.images.pop(0) 
            # Requirements say "limit 2000", maybe strict.
            # Let's enforce FIFO for stability in long runs without error.
            self.images.pop(0)
            
        image_id = f"img_{self._next_id:05d}"
        self._next_id += 1
        
        vehicle_image = VehicleImage(
            image_id=image_id,
            image_data=image.copy(),
            timestamp=time.time(),
            track_id=metadata['track_id'],
            class_name=metadata['class_name'],
            class_id=metadata['class_id'],
            region_name=metadata['region_name'],
            confidence=metadata['confidence'],
            bbox=metadata['bbox'],
            frame_number=metadata['frame_number']
        )
        
        self.images.append(vehicle_image)
        self.image_counter[metadata['class_name']] += 1
        return image_id
    
    def get_all_images(self) -> List[VehicleImage]:
        return sorted(self.images, key=lambda x: x.timestamp)
    
    def get_image_by_id(self, image_id: str) -> Optional[VehicleImage]:
        for img in self.images:
            if img.image_id == image_id:
                return img
        return None
    
    def clear_all(self) -> None:
        self.images.clear()
        self.image_counter.clear()
        self._next_id = 1
