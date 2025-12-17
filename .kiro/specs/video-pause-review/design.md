# Design Document: Video Pause and Review Feature

## Overview

Tính năng này mở rộng hệ thống đếm xe hiện tại bằng cách thêm khả năng tạm dừng video khi có xe được đếm, lưu trữ ảnh tất cả xe đã đếm, và cung cấp giao diện xem lại sau khi xử lý xong. Điều này giúp người dùng kiểm tra độ chính xác của hệ thống và lưu trữ bằng chứng trực quan.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit UI Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Video Player │  │  Inspector   │  │   Gallery    │      │
│  │   Controls   │  │    Panel     │  │    View      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  Processing Control Layer                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Pause/Resume │  │ Event Handler│  │ State Manager│      │
│  │   Manager    │  │              │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Storage Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Session    │  │    Image     │  │   Metadata   │      │
│  │   Storage    │  │   Storage    │  │   Storage    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Existing Traffic Counter Core                   │
│  (YOLODetector, SimpleTracker, TrafficCounter)              │
└─────────────────────────────────────────────────────────────┘
```

### Integration Points

1. **Video Processing Loop**: Inject pause check after counting events
2. **Event Logging**: Extend to capture and store vehicle images
3. **Session State**: Use Streamlit session_state for persistence
4. **UI Components**: Add new controls and gallery view

## Components and Interfaces

### 1. PauseController

**Purpose**: Quản lý trạng thái tạm dừng/tiếp tục của video processing

```python
class PauseController:
    def __init__(self):
        self.is_paused: bool = False
        self.auto_pause_enabled: bool = False
        self.pause_requested: bool = False
        self.current_frame: int = 0
        
    def request_pause(self) -> None:
        """Request video processing to pause"""
        
    def resume(self) -> None:
        """Resume video processing"""
        
    def should_pause(self, counting_event_occurred: bool) -> bool:
        """Check if processing should pause"""
        
    def toggle_auto_pause(self) -> None:
        """Toggle auto-pause mode"""
```

### 2. VehicleImageStorage

**Purpose**: Lưu trữ và quản lý ảnh xe đã đếm

```python
class VehicleImageStorage:
    def __init__(self):
        self.images: List[VehicleImage] = []
        self.image_counter: Dict[str, int] = {}
        
    def save_image(self, image: np.ndarray, metadata: Dict) -> str:
        """Save vehicle image with metadata, return image_id"""
        
    def get_all_images(self) -> List[VehicleImage]:
        """Get all saved images"""
        
    def get_images_by_class(self, class_name: str) -> List[VehicleImage]:
        """Get images filtered by vehicle class"""
        
    def clear_all(self) -> None:
        """Clear all saved images"""
        
    def get_counts(self) -> Dict[str, int]:
        """Get count of images by class"""
        
    def export_to_zip(self, output_path: str) -> str:
        """Export all images and metadata to ZIP file"""
```

### 3. VehicleImage (Data Model)

```python
@dataclass
class VehicleImage:
    image_id: str
    image_data: np.ndarray  # RGB format
    timestamp: float
    track_id: int
    class_name: str
    class_id: int
    region_name: str
    confidence: float
    bbox: List[int]  # [x1, y1, x2, y2]
    frame_number: int
```

### 4. GalleryView

**Purpose**: Hiển thị gallery ảnh xe đã lưu

```python
class GalleryView:
    def __init__(self, storage: VehicleImageStorage):
        self.storage = storage
        
    def render_gallery(self) -> None:
        """Render gallery view in Streamlit"""
        
    def render_image_modal(self, image_id: str) -> None:
        """Render enlarged image in modal"""
        
    def render_download_button(self) -> None:
        """Render download ZIP button"""
        
    def render_clear_button(self) -> None:
        """Render clear all images button"""
```

### 5. ImageProcessor

**Purpose**: Xử lý ảnh (resize, upscale, format conversion)

```python
class ImageProcessor:
    MIN_SIZE = 300
    
    @staticmethod
    def prepare_for_display(image: np.ndarray) -> np.ndarray:
        """Prepare image for display (ensure min size, convert format)"""
        
    @staticmethod
    def upscale_if_needed(image: np.ndarray, min_size: int = 300) -> np.ndarray:
        """Upscale image if smaller than min_size"""
        
    @staticmethod
    def crop_vehicle(frame: np.ndarray, bbox: List[int]) -> np.ndarray:
        """Crop vehicle from frame using bbox"""
```

## Data Models

### Session State Structure

```python
st.session_state = {
    # Existing
    'event_history': List[Dict],
    
    # New additions
    'pause_controller': PauseController,
    'vehicle_storage': VehicleImageStorage,
    'auto_pause_enabled': bool,
    'is_paused': bool,
    'current_pause_image': Optional[VehicleImage],
    'gallery_view_mode': str,  # 'grid' | 'list'
    'selected_image_id': Optional[str],
}
```

### Storage Format

**In-Memory (Session State)**:
```python
{
    'images': [
        {
            'image_id': 'img_001',
            'image_data': np.ndarray,  # RGB
            'timestamp': 1234567890.123,
            'track_id': 42,
            'class_name': 'car',
            'class_id': 2,
            'region_name': 'Middle Line',
            'confidence': 0.95,
            'bbox': [100, 200, 300, 400],
            'frame_number': 150
        },
        ...
    ],
    'counts': {
        'car': 10,
        'motorcycle': 5,
        'truck': 2,
        'bus': 1
    }
}
```

**ZIP Export Structure**:
```
vehicle_images_20231217_143022.zip
├── car/
│   ├── car_001_id42_frame150.jpg
│   ├── car_002_id55_frame230.jpg
│   └── ...
├── motorcycle/
│   ├── motorcycle_001_id12_frame80.jpg
│   └── ...
├── truck/
│   └── ...
├── bus/
│   └── ...
└── metadata.csv
```

**metadata.csv Format**:
```csv
image_id,filename,timestamp,track_id,class_name,region_name,confidence,bbox_x1,bbox_y1,bbox_x2,bbox_y2,frame_number
img_001,car_001_id42_frame150.jpg,1234567890.123,42,car,Middle Line,0.95,100,200,300,400,150
...
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Pause preserves tracking state
*For any* video processing session, when the system pauses and then resumes, all tracking state (track IDs, positions, velocities) should remain identical to the state at pause time.
**Validates: Requirements 1.4**

### Property 2: Auto-pause triggers on all counting events
*For any* counting event when auto-pause mode is enabled, the system should pause processing before the next frame.
**Validates: Requirements 2.2**

### Property 3: All counting events save images
*For any* counting event, the system should save exactly one vehicle image to storage with complete metadata.
**Validates: Requirements 3.1, 3.2**

### Property 4: Gallery displays chronological order
*For any* set of saved vehicle images, when displayed in gallery view, they should be ordered by timestamp in ascending order.
**Validates: Requirements 3.4**

### Property 5: ZIP contains all images
*For any* export operation, the created ZIP file should contain exactly the same number of images as stored in session storage, organized by vehicle class.
**Validates: Requirements 4.2, 4.3**

### Property 6: Image minimum size constraint
*For any* displayed vehicle image, the dimensions should be at least 300x300 pixels (upscaled if necessary).
**Validates: Requirements 5.1, 5.2**

### Property 7: Metadata completeness
*For any* saved vehicle image, all required metadata fields (timestamp, track_id, class_name, region_name, confidence, bbox, frame_number) should be present and non-null.
**Validates: Requirements 3.2, 5.3**

### Property 8: Counter consistency
*For any* point in time, the sum of class-specific counters should equal the total number of saved images.
**Validates: Requirements 7.1, 7.2, 7.4**

### Property 9: Session cleanup
*For any* new video processing session start, the previous session's image storage should be empty.
**Validates: Requirements 6.5**

### Property 10: Download preserves storage
*For any* download operation, the number of images in storage before download should equal the number after download.
**Validates: Requirements 4.5**

## Error Handling

### Error Scenarios

1. **Image Crop Failure**
   - **Cause**: Bbox outside frame boundaries
   - **Handling**: Clamp bbox to frame dimensions, log warning
   - **Recovery**: Save clamped image, continue processing

2. **Storage Full**
   - **Cause**: Too many images in session (memory limit)
   - **Handling**: Display warning at 1000 images, stop saving at 2000
   - **Recovery**: Suggest download and clear, or disable auto-save

3. **ZIP Creation Failure**
   - **Cause**: Insufficient disk space or permissions
   - **Handling**: Show error message with specific cause
   - **Recovery**: Offer alternative: download images individually

4. **Pause State Corruption**
   - **Cause**: Unexpected state transition
   - **Handling**: Reset pause controller to safe state
   - **Recovery**: Log error, allow manual resume

5. **Image Upscale Failure**
   - **Cause**: Invalid image data or extreme size
   - **Handling**: Display original image without upscaling
   - **Recovery**: Log warning, continue with original

### Error Messages

```python
ERROR_MESSAGES = {
    'storage_full': 'Đã lưu tối đa 2000 ảnh. Vui lòng tải xuống và xóa để tiếp tục.',
    'zip_failed': 'Không thể tạo file ZIP: {reason}. Thử tải từng ảnh riêng lẻ.',
    'image_crop_failed': 'Không thể cắt ảnh xe (ID: {track_id}). Bbox nằm ngoài khung hình.',
    'pause_state_error': 'Lỗi trạng thái tạm dừng. Đã reset về trạng thái an toàn.',
    'upscale_failed': 'Không thể phóng to ảnh. Hiển thị kích thước gốc.',
}
```

## Testing Strategy

### Unit Tests

1. **PauseController Tests**
   - Test pause/resume state transitions
   - Test auto-pause toggle
   - Test should_pause logic with different scenarios

2. **VehicleImageStorage Tests**
   - Test save_image with valid metadata
   - Test get_all_images returns correct order
   - Test clear_all removes all images
   - Test get_counts returns accurate counts

3. **ImageProcessor Tests**
   - Test upscale_if_needed with various sizes
   - Test crop_vehicle with valid and invalid bboxes
   - Test prepare_for_display format conversion

4. **ZIP Export Tests**
   - Test export_to_zip creates valid ZIP structure
   - Test metadata.csv contains all required fields
   - Test images are organized by class

### Property-Based Tests

1. **Property 1: Pause State Preservation**
   - Generate random tracking states
   - Pause and resume
   - Verify state equality

2. **Property 3: Image Save Completeness**
   - Generate random counting events
   - Verify each event saves exactly one image
   - Verify all metadata fields present

3. **Property 4: Chronological Ordering**
   - Generate random timestamps
   - Save images in random order
   - Verify gallery displays in chronological order

4. **Property 6: Minimum Size Constraint**
   - Generate images of various sizes
   - Verify all displayed images >= 300x300

5. **Property 8: Counter Consistency**
   - Generate random image sets
   - Verify sum of class counters equals total

### Integration Tests

1. **End-to-End Pause Flow**
   - Start video processing
   - Trigger counting event
   - Verify pause occurs
   - Click continue
   - Verify resume

2. **Full Gallery Workflow**
   - Process video with multiple counting events
   - Verify all images saved
   - Open gallery
   - Verify all images displayed
   - Download ZIP
   - Verify ZIP contents

3. **Session Cleanup**
   - Process video, save images
   - Start new session
   - Verify previous images cleared

## Performance Considerations

### Memory Management

1. **Image Storage Limits**
   - Soft limit: 1000 images (warning)
   - Hard limit: 2000 images (stop saving)
   - Average image size: ~50KB (300x300 RGB)
   - Max memory: ~100MB for 2000 images

2. **Optimization Strategies**
   - Store images as JPEG in memory (compressed)
   - Lazy load gallery images (paginate)
   - Clear images on session start
   - Offer periodic auto-download

### Processing Impact

1. **Pause Overhead**
   - Pause check: <1ms per frame
   - Image crop and save: ~5-10ms per event
   - Minimal impact on overall FPS

2. **Gallery Rendering**
   - Paginate: 20 images per page
   - Lazy load thumbnails
   - Use Streamlit caching for images

### UI Responsiveness

1. **Streamlit Optimization**
   - Use st.empty() for dynamic updates
   - Batch UI updates (every 2 frames)
   - Avoid full page rerun on pause/resume

2. **ZIP Creation**
   - Run in background (non-blocking)
   - Show progress bar
   - Estimated time: ~1s per 100 images

## UI/UX Design

### Video Controls Layout

```
┌─────────────────────────────────────────────────────────┐
│  [▶️ Start] [⏸️ Pause] [⏹️ Stop]                        │
│  [ ] Auto-pause on counting events                      │
│  Status: ⏸️ PAUSED - Vehicle detected (Car #42)        │
└─────────────────────────────────────────────────────────┘
```

### Inspector Panel (During Pause)

```
┌─────────────────────────────────────────────────────────┐
│  👁️ Inspector - PAUSED                                  │
│  ┌─────────────────────────────────────────────────┐   │
│  │                                                   │   │
│  │         [Vehicle Image 300x300]                  │   │
│  │                                                   │   │
│  └─────────────────────────────────────────────────┘   │
│  🚗 Car #42 | Confidence: 0.95                          │
│  📍 Region: Middle Line | Frame: 150                    │
│  [▶️ Continue Processing]                               │
└─────────────────────────────────────────────────────────┘
```

### Gallery View

```
┌─────────────────────────────────────────────────────────┐
│  📸 Saved Vehicles (Total: 18)                          │
│  🚗 Cars: 10 | 🏍️ Motorcycles: 5 | 🚚 Trucks: 2 | 🚌 Buses: 1 │
│  [⬇️ Download All (ZIP)] [🗑️ Clear All]                │
│  ┌─────────────────────────────────────────────────┐   │
│  │ [Grid View] [List View]                          │   │
│  │ ┌────┐ ┌────┐ ┌────┐ ┌────┐                     │   │
│  │ │ 🚗 │ │ 🚗 │ │ 🏍️ │ │ 🚗 │                     │   │
│  │ │ #42│ │ #55│ │ #12│ │ #67│                     │   │
│  │ └────┘ └────┘ └────┘ └────┘                     │   │
│  │ ┌────┐ ┌────┐ ┌────┐ ┌────┐                     │   │
│  │ │ 🚚 │ │ 🚗 │ │ 🏍️ │ │ 🚗 │                     │   │
│  │ │ #23│ │ #78│ │ #34│ │ #89│                     │   │
│  │ └────┘ └────┘ └────┘ └────┘                     │   │
│  │ [Load More...]                                    │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### Image Modal (Click to Enlarge)

```
┌─────────────────────────────────────────────────────────┐
│  ← Back to Gallery                              [✕ Close]│
│  ┌─────────────────────────────────────────────────┐   │
│  │                                                   │   │
│  │                                                   │   │
│  │         [Vehicle Image - Large View]             │   │
│  │                                                   │   │
│  │                                                   │   │
│  └─────────────────────────────────────────────────┘   │
│  🚗 Car #42                                             │
│  📊 Confidence: 0.95                                    │
│  📍 Region: Middle Line                                 │
│  🕐 Time: 2023-12-17 14:30:22                          │
│  📦 BBox: [100, 200, 300, 400]                         │
│  🎬 Frame: 150                                          │
│  [⬅️ Previous] [➡️ Next] [⬇️ Download]                 │
└─────────────────────────────────────────────────────────┘
```

## Implementation Notes

### Streamlit-Specific Considerations

1. **Session State Management**
   - Initialize storage in session_state on first run
   - Use callbacks for button actions
   - Avoid storing large objects directly (use references)

2. **Image Display**
   - Convert BGR to RGB before display
   - Use st.image() with use_column_width
   - Cache processed images with @st.cache_data

3. **File Downloads**
   - Use st.download_button for ZIP
   - Generate ZIP in memory (BytesIO)
   - Set appropriate MIME type

4. **Modal Implementation**
   - Use st.expander or st.dialog (Streamlit 1.31+)
   - Alternative: Use columns for side-by-side view

### Integration with Existing Code

**Modified Files**:
1. `app.py`: Add pause controls, gallery view, integrate PauseController
2. `counter.py`: Extend to trigger pause events
3. New file: `pause_controller.py`
4. New file: `vehicle_storage.py`
5. New file: `gallery_view.py`
6. New file: `image_processor.py`

**Minimal Changes to Core**:
- Add pause check in main processing loop
- Extend event logging to include image data
- No changes to detector.py, tracker.py, visualizer.py

## Future Enhancements

1. **Advanced Filtering**
   - Filter gallery by class, region, confidence
   - Search by track ID or time range

2. **Annotations**
   - Allow users to add notes to images
   - Mark false positives/negatives

3. **Comparison View**
   - Side-by-side comparison of multiple vehicles
   - Highlight differences

4. **Export Options**
   - Export to PDF report
   - Export to video montage
   - Export to database

5. **Cloud Storage**
   - Save images to cloud (S3, Google Drive)
   - Share gallery links

6. **Real-time Alerts**
   - Email/SMS when specific vehicle detected
   - Webhook integration
