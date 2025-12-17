# Requirements Document

## Introduction

Tính năng cho phép người dùng tạm dừng video khi có xe được đếm, xem rõ ảnh xe đó, và lưu tất cả ảnh xe để xem lại sau khi video xử lý xong. Điều này giúp người dùng kiểm tra độ chính xác của hệ thống đếm xe.

## Glossary

- **System**: Hệ thống đếm xe giao thông (Traffic Counter System)
- **User**: Người dùng ứng dụng Streamlit
- **Vehicle Image**: Ảnh cắt (crop) của xe từ bounding box
- **Counting Event**: Sự kiện khi một xe được đếm khi vượt qua vạch đếm
- **Pause State**: Trạng thái tạm dừng của video processing
- **Event Gallery**: Bộ sưu tập ảnh tất cả xe đã được đếm
- **Session Storage**: Bộ nhớ lưu trữ trong phiên làm việc của Streamlit

## Requirements

### Requirement 1

**User Story:** Là người dùng, tôi muốn tạm dừng video khi có xe được đếm, để tôi có thể xem rõ ảnh xe đó trước khi tiếp tục.

#### Acceptance Criteria

1. WHEN a counting event occurs THEN the System SHALL automatically pause video processing
2. WHEN the System pauses THEN the System SHALL display the vehicle image prominently in the inspector panel
3. WHEN the User clicks a "Continue" button THEN the System SHALL resume video processing from the paused frame
4. WHEN the System is paused THEN the System SHALL maintain all tracking state without losing data
5. WHEN the System resumes THEN the System SHALL continue processing from the exact frame where it paused

### Requirement 2

**User Story:** Là người dùng, tôi muốn có nút điều khiển để bật/tắt chế độ tự động tạm dừng, để tôi có thể chọn xem từng xe hoặc để video chạy liên tục.

#### Acceptance Criteria

1. WHEN the User accesses video processing interface THEN the System SHALL display a toggle control for auto-pause mode
2. WHEN auto-pause mode is enabled THEN the System SHALL pause on every counting event
3. WHEN auto-pause mode is disabled THEN the System SHALL process video continuously without pausing
4. WHEN the User toggles auto-pause mode THEN the System SHALL apply the setting immediately to subsequent frames
5. WHEN the System is paused manually THEN the System SHALL provide a "Continue" button regardless of auto-pause setting

### Requirement 3

**User Story:** Là người dùng, tôi muốn tất cả ảnh xe được đếm được lưu lại, để tôi có thể xem lại sau khi video xử lý xong.

#### Acceptance Criteria

1. WHEN a counting event occurs THEN the System SHALL save the vehicle image to Session Storage
2. WHEN saving vehicle images THEN the System SHALL include metadata (timestamp, track_id, class_name, region_name, confidence)
3. WHEN the User requests to view saved images THEN the System SHALL display all saved vehicle images in a gallery view
4. WHEN displaying the gallery THEN the System SHALL show images in chronological order with metadata
5. WHEN the video processing completes THEN the System SHALL retain all saved images for user review

### Requirement 4

**User Story:** Là người dùng, tôi muốn có thể tải xuống tất cả ảnh xe đã lưu, để tôi có thể lưu trữ hoặc phân tích offline.

#### Acceptance Criteria

1. WHEN the User clicks a "Download All Images" button THEN the System SHALL create a ZIP file containing all vehicle images
2. WHEN creating the ZIP file THEN the System SHALL organize images by vehicle class (car, motorcycle, truck, bus)
3. WHEN creating the ZIP file THEN the System SHALL include a CSV file with metadata for all images
4. WHEN the ZIP file is ready THEN the System SHALL provide a download link to the User
5. WHEN downloading completes THEN the System SHALL maintain the images in Session Storage for continued viewing

### Requirement 5

**User Story:** Là người dùng, tôi muốn xem ảnh xe được đếm với kích thước lớn và rõ ràng, để tôi có thể kiểm tra chi tiết.

#### Acceptance Criteria

1. WHEN displaying a vehicle image THEN the System SHALL show the image at minimum 300x300 pixels
2. WHEN the vehicle image is smaller than 300x300 THEN the System SHALL upscale the image using interpolation
3. WHEN displaying the image THEN the System SHALL show vehicle class, confidence score, and track ID
4. WHEN the User clicks on a gallery image THEN the System SHALL display the image in an enlarged modal view
5. WHEN displaying in modal view THEN the System SHALL show full metadata and allow navigation between images

### Requirement 6

**User Story:** Là người dùng, tôi muốn có thể xóa tất cả ảnh đã lưu, để tôi có thể bắt đầu phiên xử lý mới với bộ nhớ sạch.

#### Acceptance Criteria

1. WHEN the User clicks a "Clear All Images" button THEN the System SHALL remove all saved images from Session Storage
2. WHEN clearing images THEN the System SHALL display a confirmation dialog before deletion
3. WHEN the User confirms deletion THEN the System SHALL clear all images and reset the gallery view
4. WHEN clearing completes THEN the System SHALL display a success message
5. WHEN starting a new video processing session THEN the System SHALL automatically clear previous session images

### Requirement 7

**User Story:** Là người dùng, tôi muốn thấy số lượng ảnh đã lưu, để tôi biết có bao nhiêu xe đã được đếm và lưu.

#### Acceptance Criteria

1. WHEN vehicle images are saved THEN the System SHALL display a counter showing total saved images
2. WHEN the counter updates THEN the System SHALL show the count by vehicle class (cars, motorcycles, trucks, buses)
3. WHEN displaying the counter THEN the System SHALL update in real-time as new images are saved
4. WHEN the User views the gallery THEN the System SHALL show the same count information
5. WHEN images are cleared THEN the System SHALL reset all counters to zero
