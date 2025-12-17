# Quick Start: Auto-Pause Feature

## 🚀 3 Bước Đơn Giản

### Bước 1: Bật Auto-Pause
```
☑️ Auto-pause when vehicle detected
```

### Bước 2: Chạy Video
```
Click [▶️ Start Counting]
```

### Bước 3: Xem & Tiếp Tục
```
Video tự động pause khi phát hiện xe
→ Xem vehicle trong Inspector panel
→ Click [▶️ Continue] để tiếp tục
```

## 📺 Demo Flow

```
1. Video đang chạy...
   ┌─────────────┐
   │ [Frame 100] │  ← Video playing
   └─────────────┘

2. Vehicle detected! 🚗
   ┌─────────────┐     ┌──────────┐
   │ [Frame 245] │ ⏸️  │ CAR #123 │  ← Auto-pause
   └─────────────┘     └──────────┘
   
   ⏸️ PAUSED at frame 245 | Vehicle detected!

3. User clicks Continue
   ┌─────────────┐
   │ [Frame 246] │  ← Resume
   └─────────────┘

4. Repeat...
```

## 💡 Pro Tips

| Tình Huống | Giải Pháp |
|-----------|----------|
| Muốn xem nhanh | Tắt auto-pause |
| Muốn review chi tiết | Bật auto-pause |
| Pause quá nhiều | Tăng confidence threshold |
| Chỉ quan tâm kết quả cuối | Tắt auto-pause, xem Gallery sau |

## ⌨️ Controls

| Action | Method |
|--------|--------|
| Start | Click "▶️ Start Counting" |
| Pause | Auto (when vehicle detected) |
| Continue | Click "▶️ Continue" |
| Stop | Click "⏹️ Stop" |
| Disable Auto-Pause | Uncheck checkbox |

## 🎯 Use Cases

### ✅ Khi Nào Dùng

- 📚 **Training**: Dạy người khác cách hệ thống hoạt động
- 🔍 **Debugging**: Kiểm tra tại sao vehicle bị miss/false positive
- ✓ **Verification**: Đếm manual để verify accuracy
- 🎥 **Demo**: Trình diễn cho stakeholders

### ❌ Khi Nào Không Dùng

- ⚡ **Batch Processing**: Xử lý nhiều video cùng lúc
- 📊 **Production**: Chỉ cần kết quả cuối cùng
- 🕐 **Long Videos**: Video > 10 phút (sẽ mất nhiều thời gian)

## 🔧 Troubleshooting

### Q: Video không pause?
**A**: Kiểm tra checkbox "Auto-pause" đã được tích chưa

### Q: Continue button không thấy?
**A**: Button chỉ hiện khi video đang pause

### Q: Muốn pause manual?
**A**: Hiện tại chưa support, sẽ có trong version 2.0

### Q: Làm sao xem lại vehicles đã detect?
**A**: Scroll xuống phần "Recently Detected Vehicles" hoặc xem Gallery sau khi xử lý xong

---

**Need Help?** Xem [Full Documentation](AUTO_PAUSE_FEATURE.md)
