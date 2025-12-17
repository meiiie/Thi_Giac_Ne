
"""
Quick script to count vehicles using the new backend architecture.
Run from project root: python -m scripts.quick_count
"""
import sys
import os
import cv2
import logging
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.core.config import settings
from backend.app.core.utils import get_video_info
from backend.app.services.vision.detector import YOLODetector
from backend.app.services.vision.tracker import SimpleTracker
from backend.app.services.vision.counter import TrafficCounter

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def main():
    video_path = 'data/traffic.mp4'
    if not os.path.exists(video_path):
        logger.error(f"Video not found: {video_path}")
        return

    info = get_video_info(video_path)
    logger.info(f"Processing {video_path} ({info['width']}x{info['height']} @ {info['fps']} FPS)")

    detector = YOLODetector(settings.MODEL_PATH, settings.CONF_THRESHOLD, settings.IOU_THRESHOLD)
    tracker = SimpleTracker(settings.TRACK_MAX_AGE, settings.TRACK_MIN_HITS, settings.TRACK_IOU_THRESHOLD)
    
    # Simple line region
    regions = [{'name': 'Line', 'type': 'line', 'points': [[0, int(info['height']*0.7)], [info['width'], int(info['height']*0.7)]]}]
    counter = TrafficCounter(regions, settings.COUNTING_CLASSES)

    cap = cv2.VideoCapture(video_path)
    frame_count = 0
    prev_tracks = []
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        frame_count += 1
        
        detections, tracks = detector.detect_with_tracking(frame, settings.COUNTING_CLASSES, tracker)
        counter.update(tracks, prev_tracks)
        prev_tracks = tracks
        
        if frame_count % 100 == 0:
            print(f"Frame {frame_count}/{info['frame_count']}", end='\r')

    cap.release()
    print("\nDone.")
    
    counts = counter.get_class_names(detector.model.names if detector.model else {})
    print("Counts:", counts['total'])

if __name__ == "__main__":
    main()
