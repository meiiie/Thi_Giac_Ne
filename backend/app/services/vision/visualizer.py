
import logging
from typing import Dict, Any, List, Tuple
import cv2
import numpy as np

logger = logging.getLogger(__name__)

class TrafficVisualizer:
    """
    Handles visualization of detections, tracks, and counts with LARGE fonts.
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.colors = self._get_class_colors()

    def _get_class_colors(self) -> Dict[str, Tuple[int, int, int]]:
        default_colors = {
            'car': (0, 255, 0),
            'motorcycle': (255, 0, 0),
            'bus': (0, 0, 255),
            'truck': (255, 255, 0),
            'person': (255, 0, 255),
            'bicycle': (0, 255, 255)
        }
        if 'colors' in self.config:
            for cls, color in self.config['colors'].items():
                if isinstance(color, list) and len(color) == 3:
                    default_colors[cls] = tuple(color)
        return default_colors

    def _get_scale(self, frame: np.ndarray) -> float:
        h, w = frame.shape[:2]
        scale = h / 2160.0
        return max(0.4, scale)

    def draw_detections(self, frame: np.ndarray, detections: List[Dict[str, Any]]) -> np.ndarray:
        if not self.config.get('show_boxes', True): return frame
        
        scale = self._get_scale(frame)
        font_scale = 1.5 * scale
        thickness = max(1, int(4 * scale))
        
        for detection in detections:
            bbox = detection['bbox']
            cls_name = detection['cls_name']
            conf = detection['conf']
            color = self.colors.get(cls_name.lower(), (255, 255, 255))
            
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)

            if self.config.get('show_labels', True):
                label = f"{cls_name}"
                if self.config.get('show_conf', True):
                    label += f" {conf:.2f}"
                (w, h), b = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
                text_y = y1 - b - 5
                if text_y < 0: text_y = y1 + h + 10
                
                cv2.rectangle(frame, (x1, text_y - h - 5), (x1 + w + 10, text_y + b), color, -1)
                cv2.putText(frame, label, (x1 + 5, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0,0,0), thickness)
        return frame

    def draw_tracks(self, frame: np.ndarray, tracks: List[Dict[str, Any]]) -> np.ndarray:
        if not self.config.get('show_tracks', True): return frame
        
        scale = self._get_scale(frame)
        font_scale = 1.2 * scale
        thickness = max(1, int(3 * scale))

        for track in tracks:
            bbox = track['bbox']
            track_id = track['id']
            cls_name = track['cls_name']
            color = self.colors.get(cls_name.lower(), (255, 255, 255))
            label = f"ID:{track_id}"
            
            x1, y1 = int(bbox[0]), int(bbox[1])
            (w, h), b = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
            
            text_y = y1 - 10
            if text_y < 0: text_y = y1 + h + 10

            cv2.rectangle(frame, (x1, text_y - h - b - 5), (x1 + w + 10, text_y), (0,0,0), -1)
            cv2.putText(frame, label, (x1 + 5, text_y - b), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
        return frame

    def draw_regions(self, frame: np.ndarray, regions: List[Dict[str, Any]]) -> np.ndarray:
        scale = self._get_scale(frame)
        font_scale = 1.5 * scale
        thickness = max(1, int(4 * scale))
        line_thickness = max(2, int(8 * scale))

        for region in regions:
            points = np.array(region['points'], np.int32)
            color = region.get('color', [0, 255, 0])
            name = region.get('name', '')
            
            if region['type'] == 'line':
                h, w = frame.shape[:2]
                points[:, 0] = np.clip(points[:, 0], 0, w)
                points[:, 1] = np.clip(points[:, 1], 0, h)
                cv2.line(frame, tuple(points[0]), tuple(points[1]), color, line_thickness)
                if name:
                    cx, cy = (points[0][0] + points[1][0]) // 2, (points[0][1] + points[1][1]) // 2 - 20
                    (w, h), b = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
                    cv2.rectangle(frame, (cx-10, cy-h-10), (cx+w+10, cy+10), (0,0,0), -1)
                    cv2.putText(frame, name, (cx, cy), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
            elif region['type'] == 'polygon':
                cv2.polylines(frame, [points], True, color, line_thickness)
        return frame

    def draw_counts(self, frame: np.ndarray, counts: Dict[str, Any], position: Tuple[int, int] = (30, 80)) -> np.ndarray:
        if not self.config.get('show_count', True): return frame
        
        scale = self._get_scale(frame)
        font_scale = 1.8 * scale
        thickness = max(2, int(5 * scale))
        line_height = int(70 * scale)
        x, y = int(position[0]*scale), int(position[1]*scale)
        if x < 10: x=10
        if y < 30: y=30

        if 'total' in counts:
            num_lines = 1 + len(counts['total'])
            bg_h = num_lines * line_height + 20
            bg_w = int(600 * scale)
            overlay = frame.copy()
            cv2.rectangle(overlay, (x-10, y-int(60*scale)), (x+bg_w, y+bg_h-int(60*scale)), (0,0,0), -1)
            cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
            
            cv2.putText(frame, "Total Counts:", (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255,255,255), thickness)
            y += line_height
            for cls_name, count in counts['total'].items():
                color = self.colors.get(cls_name.lower(), (255,255,255))
                cv2.putText(frame, f"{cls_name}: {count}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
                y += line_height
        return frame

    def visualize_frame(self, frame: np.ndarray, detections=None, tracks=None, regions=None, counts=None, fps=None) -> np.ndarray:
        vis = frame.copy()
        if regions: vis = self.draw_regions(vis, regions)
        if detections: vis = self.draw_detections(vis, detections)
        if tracks: vis = self.draw_tracks(vis, tracks)
        if counts: vis = self.draw_counts(vis, counts)
        if fps: 
            scale = self._get_scale(vis)
            cv2.putText(vis, f"FPS: {fps:.1f}", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2*scale, (0,255,0), max(1,int(3*scale)))
        return vis
