
import logging
from typing import Dict, Any, List, Tuple, Optional
from collections import defaultdict
import math

from backend.app.core.utils import get_bbox_center, is_crossing_line, point_in_polygon

logger = logging.getLogger(__name__)

class TrafficCounter:
    """
    Handles counting logic for traffic objects crossing regions.
    Each vehicle counted ONLY ONCE in entire video.
    """

    def __init__(self, regions: List[Dict[str, Any]], classes: List[int], config: Dict[str, Any] = None):
        self.regions = regions
        self.classes = classes
        self.config = config or {}
        self.counts = defaultdict(int)
        self.region_counts = defaultdict(lambda: defaultdict(int))
        self.tracked_objects = {}
        self.lost_counted_tracks = {}

        # Log for event history
        self.event_log = []

    def update(self, tracks: List[Dict[str, Any]], prev_tracks: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        import time
        current_time = time.time()
        
        updates = {
            'new_counts': defaultdict(int),
            'total_counts': dict(self.counts),
            'current_events': []
        }

        if not prev_tracks:
            return updates

        prev_track_dict = {track['id']: track for track in prev_tracks}
        curr_track_ids = set()
        
        # Lost track handling for soft re-id (simplified)
        for prev_id, prev_track in prev_track_dict.items():
            prev_id_int = int(prev_id) if isinstance(prev_id, (int, str, float)) else prev_id
            is_present = False
            for t in tracks:
                if t['id'] == prev_id_int:
                    is_present = True
                    break
            if not is_present and prev_id_int in self.tracked_objects:
                self.lost_counted_tracks[prev_id_int] = {
                    'bbox': prev_track['bbox'],
                    'class': prev_track['cls'],
                    'timestamp': current_time
                }

        # Cleanup lost
        timeout = 3.0
        expired_ids = [tid for tid, data in self.lost_counted_tracks.items() if current_time - data['timestamp'] > timeout]
        for tid in expired_ids: del self.lost_counted_tracks[tid]

        for track in tracks:
            track_id = int(track['id'])
            curr_track_ids.add(track_id)
            cls = track['cls']
            cls_name = track.get('cls_name', f'class_{cls}')

            if cls not in self.classes: continue
            if track_id in self.tracked_objects: continue # Already counted

            curr_bbox = track['bbox']
            curr_center = get_bbox_center(curr_bbox)

            if track_id not in prev_track_dict:
                # Soft ReID Check
                closest = None
                min_dist = 100
                for lost_id, lost_data in self.lost_counted_tracks.items():
                    if lost_data['class'] != cls: continue
                    lost_center = get_bbox_center(lost_data['bbox'])
                    dist = math.sqrt((curr_center[0] - lost_center[0])**2 + (curr_center[1] - lost_center[1])**2)
                    if dist < min_dist:
                        min_dist = dist
                        closest = lost_id
                
                if closest is not None:
                    # Inherit counted status
                    self.tracked_objects[track_id] = self.tracked_objects.get(closest) 
                    del self.lost_counted_tracks[closest]
                    continue
                continue

            prev_bbox = prev_track_dict[track_id]['bbox']
            prev_center = get_bbox_center(prev_bbox)

            for region_idx, region in enumerate(self.regions):
                is_crossing = self._check_region_crossing(region, prev_center, curr_center)
                
                # Debug logging
                if is_crossing:
                    logger.info(f"CROSSING DETECTED! Track {track_id} ({cls_name}) crossed {region.get('name')}")
                
                if is_crossing:
                    self.counts[cls] += 1
                    self.region_counts[region_idx][cls] += 1
                    self.tracked_objects[track_id] = (cls, region_idx)
                    updates['new_counts'][cls] += 1
                    
                    event = {
                        'timestamp': current_time,
                        'track_id': track_id,
                        'class_id': cls,
                        'class_name': cls_name,
                        'region_idx': region_idx,
                        'region_name': region.get('name', f'region_{region_idx}'),
                        'bbox': track['bbox'],
                        'confidence': track['conf']
                    }
                    self.event_log.append(event)
                    updates['current_events'].append(event)
                    logger.info(f"EVENT CREATED: {event}")
                    break

        return updates

    def _check_region_crossing(self, region: Dict[str, Any], prev: Tuple[int, int], curr: Tuple[int, int]) -> bool:
        rtype = region['type']
        if rtype == 'line':
            return is_crossing_line(prev, curr, region['points'])
        elif rtype == 'polygon':
            prev_in = point_in_polygon(prev, region['points'])
            curr_in = point_in_polygon(curr, region['points'])
            return not prev_in and curr_in
        return False

    def get_class_names(self, class_names: Dict[int, str]) -> Dict[str, Any]:
        counts = {'total': dict(self.counts), 'by_region': {}}
        named_total = {}
        for cid, cnt in self.counts.items():
            named_total[class_names.get(cid, str(cid))] = cnt
        return {'total': named_total, 'events': len(self.event_log)}
