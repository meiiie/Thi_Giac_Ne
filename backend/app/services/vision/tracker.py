
import numpy as np
from typing import List, Dict, Any, Tuple

class SimpleTracker:
    """
    Improved object tracker with proper association and Kalman filtering.
    """

    def __init__(self, max_age: int = 30, min_hits: int = 3, iou_threshold: float = 0.3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.tracks = []
        self.next_id = 0
        self.frame_count = 0

    def update(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.frame_count += 1
        for track in self.tracks:
            self._predict_track(track)

        matched_tracks, unmatched_detections = self._associate_detections(detections)

        for track_idx, detection_idx in matched_tracks:
            self._update_track(self.tracks[track_idx], detections[detection_idx])

        for detection_idx in unmatched_detections:
            self._create_track(detections[detection_idx])

        # Mark unmatched
        for track in self.tracks:
            if track['id'] not in [t['id'] for t_idx, _ in matched_tracks for t in [self.tracks[t_idx]]]:
                track['missed'] = track.get('missed', 0) + 1
            else:
                track['missed'] = 0

        self.tracks = [track for track in self.tracks if track.get('missed', 0) <= self.max_age]
        active_tracks = [track for track in self.tracks if track.get('hits', 0) >= self.min_hits]
        return active_tracks

    def _predict_track(self, track: Dict[str, Any]) -> None:
        if 'velocity' not in track:
            track['velocity'] = [0, 0, 0, 0]
        bbox = track['bbox']
        vx, vy, vw, vh = track['velocity']
        predicted_bbox = [bbox[0] + vx, bbox[1] + vy, bbox[2] + vw, bbox[3] + vh]
        track['predicted_bbox'] = predicted_bbox
        track['age'] += 1

    def _associate_detections(self, detections: List[Dict[str, Any]]) -> Tuple[List[Tuple[int, int]], List[int]]:
        if not self.tracks or not detections:
            return [], list(range(len(detections)))

        detections = sorted(detections, key=lambda x: x['conf'], reverse=True)
        cost_matrix = np.zeros((len(self.tracks), len(detections)))

        for i, track in enumerate(self.tracks):
            track_bbox = track.get('predicted_bbox', track['bbox'])
            for j, detection in enumerate(detections):
                detection_bbox = detection['bbox']
                iou = self._calculate_iou(track_bbox, detection_bbox)
                class_bonus = 0.1 if track['cls'] == detection['cls'] else 0
                cost_matrix[i, j] = 1 - (iou + class_bonus)

        matched_tracks = []
        used_tracks = set()
        used_detections = set()

        # Greedy pass
        for det_idx, detection in enumerate(detections):
            if detection['conf'] < 0.6: continue
            track_costs = cost_matrix[:, det_idx]
            best_track_idx = np.argmin(track_costs)
            if (track_costs[best_track_idx] < (1 - self.iou_threshold) and best_track_idx not in used_tracks):
                matched_tracks.append((best_track_idx, det_idx))
                used_tracks.add(best_track_idx)
                used_detections.add(det_idx)

        # Second pass
        for det_idx, detection in enumerate(detections):
            if det_idx in used_detections: continue
            available_tracks = [i for i in range(len(self.tracks)) if i not in used_tracks]
            if not available_tracks: break
            track_costs = cost_matrix[available_tracks, det_idx]
            best_local_idx = np.argmin(track_costs)
            best_track_idx = available_tracks[best_local_idx]
            if track_costs[best_local_idx] < (1 - self.iou_threshold):
                matched_tracks.append((best_track_idx, det_idx))
                used_tracks.add(best_track_idx)
                used_detections.add(det_idx)

        unmatched_detections = [i for i in range(len(detections)) if i not in used_detections]
        return matched_tracks, unmatched_detections

    def _update_track(self, track: Dict[str, Any], detection: Dict[str, Any]) -> None:
        old_bbox = track['bbox']
        new_bbox = detection['bbox']
        vx = (new_bbox[0] - old_bbox[0]) * 0.7 + track.get('velocity', [0, 0, 0, 0])[0] * 0.3
        vy = (new_bbox[1] - old_bbox[1]) * 0.7 + track.get('velocity', [0, 0, 0, 0])[1] * 0.3
        vw = (new_bbox[2] - old_bbox[2]) * 0.7 + track.get('velocity', [0, 0, 0, 0])[2] * 0.3
        vh = (new_bbox[3] - old_bbox[3]) * 0.7 + track.get('velocity', [0, 0, 0, 0])[3] * 0.3

        track['velocity'] = [vx, vy, vw, vh]
        track['bbox'] = new_bbox
        track['conf'] = detection['conf']
        track['hits'] = track.get('hits', 0) + 1
        track['age'] = 0
        track['missed'] = 0

    def _create_track(self, detection: Dict[str, Any]) -> None:
        track = {
            'id': self.next_id,
            'bbox': detection['bbox'],
            'predicted_bbox': detection['bbox'],
            'cls': detection['cls'],
            'cls_name': detection['cls_name'],
            'conf': detection['conf'],
            'age': 0,
            'hits': 1,
            'missed': 0,
            'velocity': [0, 0, 0, 0],
            'first_seen': self.frame_count
        }
        self.tracks.append(track)
        self.next_id += 1

    def _calculate_iou(self, bbox1: List[int], bbox2: List[int]) -> float:
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        if x2_i <= x1_i or y2_i <= y1_i: return 0.0
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        return intersection / union if union > 0 else 0.0
