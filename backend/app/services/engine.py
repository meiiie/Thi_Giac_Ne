"""
Video Processing Engine with Native YOLO11 Tracking
SOTA Implementation for Traffic Counting 2024-2025
"""
import cv2
import time
import logging
import threading
import queue
import copy
import numpy as np
from typing import Optional, Dict, List, Any

from backend.app.core.config import settings
from backend.app.services.vision.detector import YOLODetector
from backend.app.services.vision.counter import TrafficCounter
from backend.app.services.storage import VehicleImageStorage
from backend.app.services.image import ImageProcessor
from backend.app.core.utils import calculate_fps

logger = logging.getLogger(__name__)


class VideoEngine:
    """
    Core video processing engine with native YOLO11 tracking.
    
    Features:
    - Native ByteTrack/BoT-SORT tracking via Ultralytics
    - Real-time visualization with Track IDs
    - Thread-safe frame streaming
    - Vehicle image cropping and storage
    """
    
    def __init__(self):
        self.status = "idle"
        self.detector: Optional[YOLODetector] = None
        self.counter: Optional[TrafficCounter] = None
        self.storage: Optional[VehicleImageStorage] = None
        
        self.cap: Optional[cv2.VideoCapture] = None
        self.processing_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.pause_event.set()
        
        self.frame_queue = queue.Queue(maxsize=10)
        self.preview_frame: Optional[np.ndarray] = None
        self.current_video_path: Optional[str] = None
        
        # Custom counting line support
        self.custom_line: Optional[List[List[int]]] = None
        self.video_width: int = 1280
        self.video_height: int = 720
        
        self.latest_stats = {
            "fps": 0.0, 
            "counts": {}, 
            "status": "idle", 
            "frame_idx": 0
        }
        
    def initialize(self):
        """Initialize detector and storage (lazy loading)."""
        logger.info("Initializing Video Engine...")
        self.detector = YOLODetector(
            model_path=settings.MODEL_PATH,
            conf_threshold=settings.CONF_THRESHOLD,
            iou_threshold=settings.IOU_THRESHOLD,
            tracker="bytetrack.yaml"  # SOTA tracker
        )
        
        # Default counting regions
        regions = [
            {'name': 'Line', 'type': 'line', 'points': [[0, 500], [1280, 500]]}
        ]
        
        self.counter = TrafficCounter(
            regions=regions,
            classes=settings.COUNTING_CLASSES
        )
        self.storage = VehicleImageStorage()
        logger.info("Video Engine initialized successfully")

    def get_preview(self, video_path: str) -> Optional[np.ndarray]:
        """Get first frame of video for preview display."""
        try:
            cap = cv2.VideoCapture(video_path)
            ret, frame = cap.read()
            
            if ret:
                # Store video dimensions for line coordinate scaling
                self.video_height, self.video_width = frame.shape[:2]
                self.preview_frame = frame
                self.current_video_path = video_path
                self.status = "ready"
                logger.info(f"Preview generated for: {video_path} ({self.video_width}x{self.video_height})")
            
            cap.release()
            return frame if ret else None
        except Exception as e:
            logger.error(f"Failed to get preview: {e}")
            return None

    def start(self, video_path: str):
        """Start video processing."""
        if self.status == "running":
            return
        if not self.detector:
            self.initialize()
        
        self.stop_event.clear()
        self.pause_event.set()
        self.current_video_path = video_path
        
        self.processing_thread = threading.Thread(
            target=self._processing_loop, 
            args=(video_path,),
            daemon=True
        )
        self.processing_thread.start()
        self.status = "running"
        logger.info(f"Started processing: {video_path}")

    def stop(self):
        """Stop video processing."""
        self.stop_event.set()
        self.pause_event.set()
        if self.processing_thread:
            self.processing_thread.join(timeout=2.0)
        self.status = "stopped"
        logger.info("Processing stopped")

    def pause(self):
        """Pause video processing."""
        self.pause_event.clear()
        self.status = "paused"

    def resume(self):
        """Resume video processing."""
        self.pause_event.set()
        self.status = "running"
    
    def set_counting_line(self, points: List[List[int]]):
        """Set custom counting line coordinates."""
        self.custom_line = points
        logger.info(f"Custom counting line set: {points}")
        
        # Update counter regions if counter exists
        if self.counter:
            self.counter.regions = [
                {
                    'name': 'Counting Line',
                    'type': 'line',
                    'points': points
                }
            ]
    
    def get_counting_line(self) -> List[List[int]]:
        """Get current counting line coordinates."""
        if self.custom_line:
            return self.custom_line
        # Return default line at 60% height
        return [[0, int(self.video_height * 0.6)], [self.video_width, int(self.video_height * 0.6)]]
    
    def clear_counting_line(self):
        """Clear custom counting line, revert to default."""
        self.custom_line = None
        logger.info("Custom counting line cleared, using default")
        
    def _processing_loop(self, video_path: str):
        """Main processing loop with native tracking."""
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            logger.error(f"Cannot open video: {video_path}")
            self.status = "error"
            return
        
        # Get video properties
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.video_width = width
        self.video_height = height
        
        # Use custom counting line if set, otherwise default to 60% height
        if self.custom_line:
            line_points = self.custom_line
            logger.info(f"Using custom counting line: {line_points}")
        else:
            line_points = [[0, int(height * 0.6)], [width, int(height * 0.6)]]
            logger.info(f"Using default counting line at 60% height")
        
        self.counter.regions = [
            {
                'name': 'Counting Line',
                'type': 'line',
                'points': line_points
            }
        ]
        
        frame_idx = 0
        start_time = time.time()
        prev_tracks = []
        
        logger.info(f"Processing video: {width}x{height}")
        
        while not self.stop_event.is_set():
            # Handle pause
            if not self.pause_event.is_set():
                time.sleep(0.1)
                continue
                
            ret, frame = self.cap.read()
            if not ret:
                self.status = "completed"
                logger.info("Video processing completed")
                break
            
            frame_idx += 1
            
            # Run detection with native tracking (SOTA approach)
            tracks, annotated_frame = self.detector.track(
                frame, 
                classes=settings.COUNTING_CLASSES,
                persist=True
            )
            
            # Convert tracks to format expected by counter
            track_dicts = []
            for track in tracks:
                track_dicts.append({
                    'id': track['id'],
                    'bbox': track['bbox'],
                    'cls': track['cls'],
                    'cls_name': track['cls_name'],
                    'conf': track['conf'],
                    'center': track['center']
                })
            
            # Update counter
            updates = self.counter.update(track_dicts, prev_tracks)
            prev_tracks = copy.deepcopy(track_dicts)
            
            # Debug: Log events count
            if updates.get('current_events'):
                logger.info(f"Frame {frame_idx}: {len(updates['current_events'])} new events detected")
            
            # Save cropped images for events (vehicles crossing line)
            for event in updates.get('current_events', []):
                try:
                    crop = ImageProcessor.crop_vehicle(frame, event['bbox'])
                    rgb = ImageProcessor.prepare_for_display(crop, convert_to_rgb=True)
                    meta = {
                        'track_id': event['track_id'],
                        'class_name': event['class_name'],
                        'class_id': event['class_id'],
                        'region_name': event['region_name'],
                        'confidence': event['confidence'],
                        'bbox': event['bbox'],
                        'frame_number': frame_idx
                    }
                    self.storage.save_image(rgb, meta)
                    logger.debug(f"Saved image for track {event['track_id']}")
                except Exception as e:
                    logger.error(f"Failed to save image: {e}")

            # Draw counting line on annotated frame
            for region in self.counter.regions:
                p1 = tuple(region['points'][0])
                p2 = tuple(region['points'][1])
                cv2.line(annotated_frame, p1, p2, (0, 0, 255), 3)
                
                # Draw count on line
                mid_x = (p1[0] + p2[0]) // 2
                mid_y = (p1[1] + p2[1]) // 2
                total = sum(self.counter.counts.values())
                cv2.putText(
                    annotated_frame, 
                    f"Count: {total}", 
                    (mid_x - 50, mid_y - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    1.0, 
                    (0, 0, 255), 
                    2
                )

            # Update stats
            fps = calculate_fps(start_time, frame_idx)
            class_counts = self.counter.get_class_names(
                self.detector.model.names if self.detector.model else {}
            )
            
            self.latest_stats = {
                "fps": fps,
                "counts": class_counts.get('total', {}),
                "status": self.status,
                "frame_idx": frame_idx
            }
            
            # Push frame to queue for streaming
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
            self.frame_queue.put(annotated_frame)
            
        self.cap.release()
        logger.info("Video capture released")


# Singleton instance
engine = VideoEngine()
