# Pause Controls Guide

## 🎮 Vị Trí Các Nút Điều Khiển

### Khi Video Đang Chạy (PROCESSING)

```
┌─────────────────────────────────────────────────────────┐
│ 3. Process Media                                        │
├─────────────────────────────────────────────────────────┤
│ [▶️ Start]  [⏹️ Stop]  [        ]  ← Continue ẩn       │
│                                                          │
│ ☑️ Auto-pause when vehicle detected        ✓ ON        │
├──────────────────────────┬──────────────────────────────┤
│                          │                              │
│  Live Feed               │  👁️ Inspector                │
│  [Video đang chạy...]    │  (Waiting for detection...)  │
│                          │                              │
└──────────────────────────┴──────────────────────────────┘
```

### Khi Video Bị Pause (PAUSED) ⏸️

```
┌─────────────────────────────────────────────────────────┐
│ ⏸️ VIDEO PAUSED - Vehicle detected in Inspector!       │
├─────────────────────────────────────────────────────────┤
│ [▶️ Continue]  [⏹️ Stop]  [🔄 Disable Auto-Pause]      │
│                                                          │
│ ℹ️ Paused at frame 245. Review vehicle in Inspector →  │
├──────────────────────────┬──────────────────────────────┤
│                          │                              │
│  Live Feed               │  👁️ Inspector                │
│  [Frame 245 - Paused]    │  ┌────────────────────────┐ │
│                          │  │  [Vehicle Image]       │ │
│                          │  │  TRUCK #21             │ │
│                          │  │  Confidence: 0.36      │ │
│                          │  └────────────────────────┘ │
└──────────────────────────┴──────────────────────────────┘
```

## 🎯 3 Nút Điều Khiển Khi Pause

### 1. ▶️ Continue (Primary Action)
- **Màu**: Xanh (Primary)
- **Chức năng**: Tiếp tục video từ frame đã pause
- **Khi nào dùng**: Sau khi xem xong vehicle trong Inspector

### 2. ⏹️ Stop
- **Màu**: Xám (Secondary)
- **Chức năng**: Dừng hẳn video, không tiếp tục nữa
- **Khi nào dùng**: Muốn kết thúc xử lý video

### 3. 🔄 Disable Auto-Pause
- **Màu**: Xám (Secondary)
- **Chức năng**: Tắt auto-pause VÀ tiếp tục video
- **Khi nào dùng**: Không muốn pause nữa, xem liên tục

## 📍 Tại Sao Không Thấy Nút?

### Nguyên Nhân 1: Video Chưa Pause
```
❌ WRONG: Video đang chạy
→ Nút Continue chưa xuất hiện
→ Chờ vehicle được detect

✓ CORRECT: Vehicle detected → Auto-pause
→ Nút Continue xuất hiện
→ Click để tiếp tục
```

### Nguyên Nhân 2: Cần Scroll Lên
```
❌ WRONG: Đang xem video ở dưới
→ Các nút ở trên, không thấy
→ Cần scroll lên

✓ CORRECT: Sau khi pause
→ Control panel xuất hiện NGAY TRÊN video
→ Không cần scroll
```

### Nguyên Nhân 3: Auto-Pause Chưa Bật
```
❌ WRONG: Checkbox chưa tích
→ Video không tự động pause
→ Không có nút Continue

✓ CORRECT: Tích checkbox
→ Video tự động pause khi detect
→ Nút Continue xuất hiện
```

## 🔄 Flow Hoàn Chỉnh

```
1. Bật Auto-Pause
   ☑️ Auto-pause when vehicle detected

2. Start Video
   [▶️ Start Counting]

3. Video Chạy...
   [Live Feed đang chạy]
   [Inspector: Waiting...]

4. Vehicle Detected! 🚗
   ⏸️ VIDEO PAUSED
   [▶️ Continue]  [⏹️ Stop]  [🔄 Disable]
   
5. Xem Vehicle
   Inspector shows: TRUCK #21
   Confidence: 0.36

6. Chọn Action:
   
   Option A: Continue
   → Click [▶️ Continue]
   → Video tiếp tục từ frame 246
   
   Option B: Stop
   → Click [⏹️ Stop]
   → Kết thúc xử lý
   
   Option C: Disable Auto-Pause
   → Click [🔄 Disable Auto-Pause]
   → Video tiếp tục KHÔNG pause nữa
```

## 💡 Pro Tips

### Tip 1: Xem Nhanh Nhiều Vehicles
```
1. Bật auto-pause
2. Khi pause, xem vehicle
3. Click Continue (hoặc Space - coming soon)
4. Repeat
```

### Tip 2: Xem Liên Tục
```
1. Tắt auto-pause (bỏ tích checkbox)
2. Video chạy liên tục
3. Xem tất cả vehicles trong Gallery sau
```

### Tip 3: Pause Một Lần Rồi Tiếp Tục
```
1. Bật auto-pause
2. Pause lần đầu → Xem vehicle
3. Click [🔄 Disable Auto-Pause]
4. Video tiếp tục không pause nữa
```

## 🐛 Troubleshooting

### Q: Tôi không thấy nút Continue?
**A**: Kiểm tra:
1. Video đã pause chưa? (Có thông báo "⏸️ VIDEO PAUSED" không?)
2. Auto-pause đã bật chưa? (Checkbox có tích không?)
3. Có vehicle nào được detect chưa? (Inspector có hiển thị gì không?)

### Q: Click Continue nhưng không có gì xảy ra?
**A**: 
- Streamlit đang rerun (mất ~1-2s)
- Chờ một chút, video sẽ tiếp tục
- Nếu vẫn không được, check console log

### Q: Muốn pause manual (không phải auto)?
**A**: 
- Hiện tại chưa support pause manual
- Sẽ có trong Phase 2 (Architecture refactoring)
- Workaround: Bật auto-pause, chờ vehicle detect

### Q: Nút bị che bởi video?
**A**: 
- Đã fix! Control panel xuất hiện TRÊN video khi pause
- Không cần scroll
- Nếu vẫn bị che, báo bug

## 🎨 UI States

### State 1: Idle (Chưa Start)
```
[▶️ Start Counting]  [⏹️ Stop]  [        ]
☐ Auto-pause when vehicle detected    ○ OFF
```

### State 2: Processing (Đang Chạy)
```
[▶️ Start Counting]  [⏹️ Stop]  [        ]
☑️ Auto-pause when vehicle detected    ✓ ON
```

### State 3: Paused (Đã Dừng)
```
⏸️ VIDEO PAUSED - Vehicle detected!
[▶️ Continue]  [⏹️ Stop]  [🔄 Disable Auto-Pause]
ℹ️ Paused at frame 245. Review vehicle →
```

### State 4: Stopped (Kết Thúc)
```
✅ Processing Complete!
[View Gallery]  [Process Another Video]
```

## 📱 Responsive Design

### Desktop (Wide Screen)
```
┌─────────────────────────────────────────────┐
│ [▶️ Continue]  [⏹️ Stop]  [🔄 Disable]     │
└─────────────────────────────────────────────┘
```

### Mobile (Narrow Screen)
```
┌──────────────┐
│ [▶️ Continue]│
├──────────────┤
│ [⏹️ Stop]    │
├──────────────┤
│ [🔄 Disable] │
└──────────────┘
```

## 🚀 Coming Soon (Phase 2)

### Keyboard Shortcuts
```
Space    → Continue
P        → Toggle Pause
Esc      → Stop
←/→      → Frame-by-frame
```

### Floating Control Bar
```
┌─────────────────────────────────────┐
│ ⏸️ [▶️] [⏹️] [🔄] Frame: 245/1000 │
└─────────────────────────────────────┘
     ↑ Always visible at bottom
```

---

**Version**: 2.0 (Enhanced Controls)  
**Last Updated**: December 17, 2025  
**Status**: ✅ Fixed - Controls now always visible when paused
