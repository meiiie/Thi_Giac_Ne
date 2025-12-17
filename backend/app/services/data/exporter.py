
import csv
import json
import os
from datetime import datetime
from typing import Dict, Any, List
from backend.app.core.utils import ensure_dir

class DataExporter:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.output_dir = config.get('output_dir', 'data/results/')
        ensure_dir(self.output_dir)

    def export_counts_csv(self, counts: Dict[str, Any], timestamp: float = None) -> str:
        if timestamp is None:
            import time
            timestamp = time.time()
        dt = datetime.fromtimestamp(timestamp)
        filename = f"traffic_counts_{dt.strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Timestamp', 'Region', 'Class', 'Count'])
            for class_name, count in counts.get('total', {}).items():
                writer.writerow([dt.isoformat(), 'TOTAL', class_name, count])
            for region_name, region_counts in counts.get('by_region', {}).items():
                for class_name, count in region_counts.items():
                    writer.writerow([dt.isoformat(), region_name, class_name, count])
        return filepath

    def export_data(self, counts: Dict[str, Any], events: List[Dict[str, Any]] = None, timestamp: float = None) -> Dict[str, str]:
        exported_files = {}
        if self.config.get('enabled', True):
            format_type = self.config.get('format', 'csv').lower()
            if format_type == 'csv':
                filepath = self.export_counts_csv(counts, timestamp)
                exported_files['counts_csv'] = filepath
        return exported_files
