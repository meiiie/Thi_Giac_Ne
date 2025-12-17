
"""
Script to create a visualization video.
Run from project root: python -m scripts.render_video
"""
import sys
import os
import cv2
import logging
import time
from pathlib import Path
import copy

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.core.config import settings
from backend.app.core.utils import get_video_info
from backend.app.services.vision.detector import YOLODetector
from backend.app.services.vision.tracker import SimpleTracker
from backend.app.services.vision.counter import TrafficCounter
from backend.app.services.vision.visualizer import TrafficVisualizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    video_path = 'data/videos/1.mp4'
    output_path = 'data/videos/1_vis.mp4'
    
    if not os.path.exists(video_path): return

    info = get_video_info(video_path)
    detector = YOLODetector(settings.MODEL_PATH)
    tracker = SimpleTracker()
    regions = [{'name': 'Line', 'type': 'line', 'points': [[0, int(info['height']*0.7)], [info['width'], int(info['height']*0.7)]]}]
    counter = TrafficCounter(regions, settings.COUNTING_CLASSES)
    visualizer = TrafficVisualizer({'show_boxes': True, 'show_tracks': True, 'show_count': True})

    cap = cv2.VideoCapture(video_path)
    writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), info['fps'], (info['width'], info['height']))
    
    frame_count = 0
    prev_tracks = []
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        frame_count += 1
        
        detections, tracks = detector.detect_with_tracking(frame, settings.COUNTING_CLASSES, tracker)
        counter.update(tracks, prev_tracks)
        prev_tracks = copy.deepcopy(tracks)
        
        counts = counter.get_class_names(detector.model.names)
        vis_frame = visualizer.visualize_frame(frame, detections, tracks, regions, counts, fps=30.0) # Mock FPS for rendering
        writer.write(vis_frame)
        
        if frame_count % 50 == 0:
            print(f"Rendered {frame_count}/{info['frame_count']}", end='\r')

    cap.release()
    writer.release()
    print(f"\nSaved to {output_path}")

if __name__ == "__main__":
    main()
