
import logging
from typing import List, Tuple
import numpy as np
import cv2

logger = logging.getLogger(__name__)

class ImageProcessor:
    MIN_SIZE = 300
    
    @staticmethod
    def crop_vehicle(frame: np.ndarray, bbox: List[int]) -> np.ndarray:
        if len(bbox) != 4:
            raise ValueError(f"Invalid bbox format: {len(bbox)}")
        x1, y1, x2, y2 = bbox
        h, w = frame.shape[:2]
        x1 = max(0, min(x1, w - 1))
        y1 = max(0, min(y1, h - 1))
        x2 = max(0, min(x2, w))
        y2 = max(0, min(y2, h))
        if x2 <= x1 or y2 <= y1:
            raise ValueError("Invalid crop region")
        return frame[y1:y2, x1:x2].copy()
    
    @staticmethod
    def prepare_for_display(image: np.ndarray, convert_to_rgb: bool = True) -> np.ndarray:
        h, w = image.shape[:2]
        if h < ImageProcessor.MIN_SIZE or w < ImageProcessor.MIN_SIZE:
             scale = max(ImageProcessor.MIN_SIZE / h, ImageProcessor.MIN_SIZE / w)
             image = cv2.resize(image, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
             
        if convert_to_rgb:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return image
