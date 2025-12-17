<div align="center">

# TrafficAI

**Hệ Thống Đếm và Phân Loại Phương Tiện Giao Thông Thời Gian Thực**

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Electron](https://img.shields.io/badge/Electron-29.0-47848F?logo=electron&logoColor=white)](https://electronjs.org)
[![React](https://img.shields.io/badge/React-18.0-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![YOLO](https://img.shields.io/badge/YOLO-v11-FF6F00)](https://ultralytics.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

Developed by **HoLiLiHu** | [The Wiii Lab](https://github.com/meiiie)

</div>

---

## Giới Thiệu

TrafficAI là hệ thống AI phát hiện và đếm phương tiện giao thông theo thời gian thực, được xây dựng trên nền tảng công nghệ tiên tiến nhất (State-of-the-Art) năm 2024-2025:

- **YOLO v11** - Object Detection với độ chính xác cao
- **ByteTrack** - Multi-Object Tracking từ Ultralytics
- **FastAPI** - Backend Python hiệu năng cao
- **Electron + React** - Desktop Application đa nền tảng

---

## Tính Năng

| Tính Năng | Mô Tả |
|-----------|-------|
| Phát Hiện Real-time | Nhận diện Ô tô, Xe máy, Xe buýt, Xe tải |
| Đếm Chính Xác | Mỗi phương tiện chỉ được đếm một lần duy nhất |
| Giao Diện Tiếng Việt | UI chuyên nghiệp với chế độ Sáng/Tối |
| Zoom In/Out | Phóng to thu nhỏ video và hình ảnh |
| Vẽ Đường Đếm | Tùy chỉnh vị trí đường đếm phương tiện |
| Lưu Ảnh Tự Động | Chụp phương tiện khi qua đường đếm |
| Cài Đặt Runtime | Điều chỉnh confidence, IoU, tracking parameters |

---

## Kiến Trúc Hệ Thống

```
traffic_counting/
├── backend/                     # Python Backend
│   └── app/
│       ├── api/v1/              # REST API Endpoints
│       ├── core/                # Configuration, Utilities
│       └── services/vision/     # Detection, Tracking, Counting
├── frontend/                    # Desktop Application
│   ├── electron/                # Main Process, IPC Handlers
│   └── src/
│       ├── components/          # React UI Components
│       ├── contexts/            # State Management
│       └── services/            # API Client
├── models/                      # YOLO Weights
├── data/                        # Output Directory
└── run_app.bat                  # Quick Start Script
```

---

## Yêu Cầu Hệ Thống

| Thành Phần | Yêu Cầu |
|------------|---------|
| Python | 3.9 hoặc cao hơn |
| Node.js | 16 hoặc cao hơn |
| GPU | NVIDIA với CUDA (khuyến nghị) |
| RAM | 8GB hoặc cao hơn |

---

## Hướng Dẫn Cài Đặt

### 1. Cài Đặt Backend

```bash
# Tạo virtual environment
python -m venv .venv

# Kích hoạt (Windows)
.\.venv\Scripts\activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### 2. Cài Đặt Frontend

```bash
cd frontend
npm install
```

---

## Khởi Chạy Ứng Dụng

### Phương pháp 1: Script tự động

Double-click vào file `run_app.bat` trong thư mục gốc.

### Phương pháp 2: Dòng lệnh

```bash
cd frontend
npm run electron:dev
```

---

## Cấu Hình

### Detection Parameters

| Tham Số | Giá Trị Mặc Định | Mô Tả |
|---------|------------------|-------|
| `CONF_THRESHOLD` | 0.5 | Ngưỡng độ tin cậy để phát hiện phương tiện |
| `IOU_THRESHOLD` | 0.45 | Ngưỡng IoU cho Non-Maximum Suppression |

### Tracking Parameters

| Tham Số | Giá Trị Mặc Định | Mô Tả |
|---------|------------------|-------|
| `TRACK_MAX_AGE` | 30 | Số frame ghi nhớ đối tượng mất dấu |
| `TRACK_MIN_HITS` | 3 | Số lần phát hiện cần để xác nhận track |

---

## CLI Tools

```bash
# Đếm phương tiện nhanh (không cần UI)
python -m scripts.quick_count

# Render video với visualization
python -m scripts.render_video
```

---

## Changelog

### Version 2.0.0 (2025-12-18)

**Giao Diện**
- Hỗ trợ giao diện Tiếng Việt hoàn toàn
- Chế độ Sáng/Tối với toggle button
- Custom Title Bar với window controls

**Tính Năng**
- Zoom In/Out cho video stream và hình ảnh
- Vẽ đường đếm tùy chỉnh trên video preview
- Di chuyển controls vào tab Video

### Version 1.0.0

- YOLO v11 object detection
- ByteTrack multi-object tracking
- Basic desktop UI

---

## Đóng Góp

Chúng tôi hoan nghênh mọi đóng góp từ cộng đồng. Vui lòng tạo Issue hoặc Pull Request trên GitHub.

---

## Giấy Phép

Dự án được phát hành theo giấy phép MIT. Xem file [LICENSE](LICENSE) để biết thêm chi tiết.

---

<div align="center">

**TrafficAI** | Developed by **HoLiLiHu** | [The Wiii Lab](https://github.com/meiiie)

</div>
