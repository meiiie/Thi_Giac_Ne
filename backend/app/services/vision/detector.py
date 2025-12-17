"""
YOLO11 Detector with Native ByteTrack/BoT-SORT Tracking
SOTA Implementation following Ultralytics Best Practices 2024-2025
"""
import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from ultralytics import YOLO

logger = logging.getLogger(__name__)

# Color palette for different classes (BGR format)
CLASS_COLORS = {
    'car': (0, 255, 0),        # Green
    'motorcycle': (255, 165, 0), # Orange
    'bus': (255, 0, 0),         # Blue
    'truck': (0, 0, 255),       # Red
    'person': (255, 255, 0),    # Cyan
    'bicycle': (255, 0, 255),   # Magenta
}
DEFAULT_COLOR = (0, 255, 0)


class YOLODetector:
    """
    YOLO11 Detector with Native Ultralytics Tracking.
    
    Uses ByteTrack by default for optimal speed/accuracy balance.
    Supports BoT-SORT for higher accuracy requirements.
    """

    def __init__(
        self, 
        model_path: str, 
        conf_threshold: float = 0.5, 
        iou_threshold: float = 0.45,
        tracker: str = "bytetrack.yaml"  # or "botsort.yaml"
    ):
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.tracker_config = tracker
        self.model: Optional[YOLO] = None
        self._load_model()

    def _load_model(self) -> None:
        """Load YOLO model."""
        try:
            self.model = YOLO(self.model_path)
            logger.info(f"Loaded YOLO model: {self.model_path}")
            logger.info(f"Using tracker: {self.tracker_config}")
        except Exception as e:
            logger.error(f"Failed to load model {self.model_path}: {e}")
            raise

    def detect(
        self, 
        frame: np.ndarray, 
        classes: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Run detection only (no tracking).
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        try:
            results = self.model(
                frame,
                conf=self.conf_threshold,
                iou=self.iou_threshold,
                classes=classes,
                verbose=False,
                imgsz=640
            )
            return self._parse_results(results)
        except Exception as e:
            logger.error(f"Detection failed: {e}")
            return []

    def track(
        self, 
        frame: np.ndarray, 
        classes: Optional[List[int]] = None,
        persist: bool = True
    ) -> Tuple[List[Dict[str, Any]], np.ndarray]:
        """
        Run detection with native Ultralytics tracking (ByteTrack/BoT-SORT).
        
        Returns:
            tracks: List of tracked objects with IDs
            annotated_frame: Frame with visualization
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        try:
            # Use native tracking - this is the SOTA approach
            results = self.model.track(
                frame,
                conf=self.conf_threshold,
                iou=self.iou_threshold,
                classes=classes,
                persist=persist,  # Maintain track history across frames
                tracker=self.tracker_config,
                verbose=False,
                imgsz=640
            )
            
            tracks = []
            annotated_frame = frame.copy()
            
            for result in results:
                boxes = result.boxes
                if boxes is not None and boxes.id is not None:
                    for i in range(len(boxes)):
                        bbox = boxes.xyxy[i].cpu().numpy().astype(int).tolist()
                        conf = float(boxes.conf[i].cpu().numpy())
                        cls = int(boxes.cls[i].cpu().numpy())
                        track_id = int(boxes.id[i].cpu().numpy())
                        cls_name = result.names[cls] if result.names else str(cls)
                        
                        x1, y1, x2, y2 = bbox
                        center = [(x1 + x2) // 2, (y1 + y2) // 2]
                        
                        track = {
                            'id': track_id,
                            'bbox': bbox,
                            'conf': conf,
                            'cls': cls,
                            'cls_name': cls_name,
                            'center': center
                        }
                        tracks.append(track)
                        
                        # Draw visualization
                        color = CLASS_COLORS.get(cls_name.lower(), DEFAULT_COLOR)
                        self._draw_track(annotated_frame, track, color)
            
            return tracks, annotated_frame
            
        except Exception as e:
            logger.error(f"Tracking failed: {e}")
            return [], frame

    def _parse_results(self, results) -> List[Dict[str, Any]]:
        """Parse YOLO results into detection list."""
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for i in range(len(boxes)):
                    bbox = boxes.xyxy[i].cpu().numpy().astype(int).tolist()
                    conf = float(boxes.conf[i].cpu().numpy())
                    cls = int(boxes.cls[i].cpu().numpy())
                    cls_name = result.names[cls] if result.names else str(cls)
                    
                    x1, y1, x2, y2 = bbox
                    center = [(x1 + x2) // 2, (y1 + y2) // 2]
                    
                    detections.append({
                        'bbox': bbox,
                        'conf': conf,
                        'cls': cls,
                        'cls_name': cls_name,
                        'center': center
                    })
        return detections

    def _draw_track(
        self, 
        frame: np.ndarray, 
        track: Dict[str, Any], 
        color: Tuple[int, int, int]
    ) -> None:
        """Draw tracking visualization on frame."""
        import cv2
        
        x1, y1, x2, y2 = track['bbox']
        track_id = track['id']
        cls_name = track['cls_name']
        conf = track['conf']
        
        # Draw bounding box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Draw label background
        label = f"ID-{track_id} {cls_name} {conf:.2f}"
        (label_w, label_h), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x1, y1 - label_h - 10), (x1 + label_w, y1), color, -1)
        
        # Draw label text
        cv2.putText(
            frame, label, (x1, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
        )
        
        # Draw center point
        cx, cy = track['center']
        cv2.circle(frame, (cx, cy), 4, color, -1)

    def get_first_frame(self, video_path: str) -> Optional[np.ndarray]:
        """Get the first frame of a video for preview."""
        import cv2
        cap = cv2.VideoCapture(video_path)
        ret, frame = cap.read()
        cap.release()
        return frame if ret else None
