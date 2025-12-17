
import cv2
import numpy as np
import os
from pathlib import Path
from typing import Tuple, List, Dict, Any

def get_video_info(video_path: str) -> Dict[str, Any]:
    """Get video metadata."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    info = {
        'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'fps': cap.get(cv2.CAP_PROP_FPS),
        'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        'duration': 0
    }
    
    if info['fps'] > 0:
        info['duration'] = info['frame_count'] / info['fps']
        
    cap.release()
    return info

def calculate_fps(start_time: float, frame_count: int) -> float:
    """Calculate current FPS."""
    import time
    if frame_count == 0:
        return 0.0
    elapsed = time.time() - start_time
    return frame_count / elapsed if elapsed > 0 else 0.0

def ensure_dir(dir_path: str) -> None:
    """Ensure directory exists."""
    os.makedirs(dir_path, exist_ok=True)

# --- Geometry Utils ---

def point_in_polygon(point: Tuple[int, int], polygon: List[List[int]]) -> bool:
    """Check if point is inside polygon using OpenCV."""
    pts = np.array(polygon, np.int32)
    pts = pts.reshape((-1, 1, 2))
    # measureDist=False returns +1 if inside, -1 if outside, 0 if on edge
    result = cv2.pointPolygonTest(pts, point, False)
    return result >= 0

def is_crossing_line(prev_point: Tuple[int, int], curr_point: Tuple[int, int], line: List[List[int]]) -> bool:
    """
    Check if a segment (prev -> curr) intersects with a line segment.
    """
    p1 = np.array(prev_point)
    p2 = np.array(curr_point)
    l1 = np.array(line[0])
    l2 = np.array(line[1])

    # Vector math for intersection
    def ccw(A, B, C):
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

    return ccw(p1, l1, l2) != ccw(p2, l1, l2) and ccw(p1, p2, l1) != ccw(p1, p2, l2)

def get_bbox_center(bbox: List[int]) -> Tuple[int, int]:
    """Get center point (x, y) of a bounding box [x1, y1, x2, y2]."""
    x1, y1, x2, y2 = bbox
    return (int((x1 + x2) / 2), int((y1 + y2) / 2))
