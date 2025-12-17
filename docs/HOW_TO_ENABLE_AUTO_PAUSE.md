# How to Enable Auto-Pause - Step by Step

## 🎯 Vấn Đề: Không Thấy Nút Continue?

**Nguyên nhân**: Auto-pause chưa được BẬT!

## ✅ Giải Pháp: 3 Bước Đơn Giản

### Bước 1: Tìm Checkbox ☑️

Scroll xuống phần **"3. Process Media"**, bạn sẽ thấy:

```
⏸️ Auto-Pause Settings
┌────────────────────────────────────────────┐
│ ☐ Enable auto-pause when vehicle detected │  ← TICK VÀO ĐÂY!
│ 👆 Tick the checkbox above to enable      │
└────────────────────────────────────────────┘
     ○ DISABLED  ⚠️
```

### Bước 2: TÍCH VÀO CHECKBOX ✅

Click vào checkbox để bật:

```
⏸️ Auto-Pause Settings
┌────────────────────────────────────────────┐
│ ☑️ Enable auto-pause when vehicle detected│  ← ĐÃ TÍCH!
└────────────────────────────────────────────┘
     ✓ ENABLED  ✅
```

### Bước 3: Start Video

Click nút **"▶️ Start Counting"**

```
[▶️ Start Counting]  [⏹️ Stop]
```

## 🎬 Sau Khi Bật Auto-Pause

### Khi Video Đang Chạy

```
⏸️ Auto-Pause Settings
☑️ Enable auto-pause when vehicle detected
     ✓ ENABLED  ✅

ℹ️ Auto-pause is ON. Video will pause when vehicles are detected.

┌─────────────────────────────────────┐
│ Live Feed                           │
│ [Video đang chạy...]                │
└─────────────────────────────────────┘
```

### Khi Vehicle Được Detect → AUTO-PAUSE! ⏸️

```
⏸️ VIDEO PAUSED - Vehicle detected in Inspector!
┌──────────────────────────────────────────────────┐
│ [▶️ Continue]  [⏹️ Stop]  [🔄 Disable Auto-Pause]│
└──────────────────────────────────────────────────┘

ℹ️ Paused at frame 245. Review vehicle in Inspector →

┌─────────────────────┬──────────────────────┐
│ Live Feed           │ 👁️ Inspector         │
│ [Frame 245 - Paused]│ [Vehicle Image]      │
│                     │ TRUCK #21            │
│                     │ Confidence: 0.36     │
└─────────────────────┴──────────────────────┘
```

**BÂY GIỜ BẠN THẤY 3 NÚT:**
1. **▶️ Continue** - Tiếp tục video
2. **⏹️ Stop** - Dừng hẳn
3. **🔄 Disable Auto-Pause** - Tắt auto-pause

## 📸 Screenshots So Sánh

### ❌ SAI: Auto-Pause TẮT

```
3. Process Media
[▶️ Start Counting]  [⏹️ Stop]

☐ Enable auto-pause when vehicle detected  ← CHƯA TÍCH!
     ○ DISABLED  ⚠️

ℹ️ Auto-pause is OFF. Video will run continuously.
```

**Kết quả**: Video chạy liên tục, KHÔNG pause, KHÔNG có nút Continue

### ✅ ĐÚNG: Auto-Pause BẬT

```
3. Process Media
[▶️ Start Counting]  [⏹️ Stop]

☑️ Enable auto-pause when vehicle detected  ← ĐÃ TÍCH!
     ✓ ENABLED  ✅
```

**Kết quả**: Video pause khi detect vehicle, CÓ nút Continue

## 🔍 Cách Kiểm Tra Auto-Pause Đã Bật Chưa

### Indicator 1: Checkbox
```
☑️ Enable auto-pause when vehicle detected  ← Có dấu tích ✓
```

### Indicator 2: Status Badge
```
✓ ENABLED  ✅  ← Màu xanh, có icon ✅
```

### Indicator 3: Info Message
```
ℹ️ Auto-pause is ON. Video will pause when vehicles are detected.
```

## 🎯 Checklist Hoàn Chỉnh

Trước khi start video, kiểm tra:

- [ ] Đã tích checkbox "Enable auto-pause when vehicle detected"
- [ ] Thấy badge "✓ ENABLED" màu xanh
- [ ] Thấy message "Auto-pause is ON"
- [ ] Click "▶️ Start Counting"
- [ ] Chờ vehicle được detect
- [ ] Video sẽ tự động pause
- [ ] Thấy 3 nút: Continue, Stop, Disable

## 💡 Tips

### Tip 1: Bật/Tắt Nhanh
```
Muốn bật:  Tích checkbox
Muốn tắt:  Bỏ tích checkbox
```

### Tip 2: Kiểm Tra Nhanh
```
Nhìn badge:
✓ ENABLED  ✅  → Đã bật
○ DISABLED ⚠️  → Chưa bật
```

### Tip 3: Tắt Trong Lúc Pause
```
Nếu đang pause mà muốn tiếp tục không pause nữa:
→ Click [🔄 Disable Auto-Pause]
→ Video tiếp tục VÀ tắt auto-pause
```

## 🐛 Troubleshooting

### Q: Tôi đã tích checkbox nhưng vẫn không pause?
**A**: Kiểm tra:
1. Badge có hiện "✓ ENABLED" không?
2. Có vehicle nào được detect không? (Xem Inspector)
3. Confidence threshold có quá cao không? (Giảm xuống 0.3)

### Q: Checkbox bị ẩn, không thấy?
**A**: 
- Scroll xuống phần "3. Process Media"
- Tìm section "⏸️ Auto-Pause Settings"
- Checkbox nằm ngay dưới heading đó

### Q: Tích checkbox rồi nhưng badge vẫn "DISABLED"?
**A**: 
- Streamlit chưa update
- Refresh page (F5)
- Hoặc click vào checkbox 2 lần (tắt rồi bật lại)

### Q: Muốn pause manual (không phải auto)?
**A**: 
- Hiện tại chưa support
- Workaround: Bật auto-pause, chờ vehicle detect
- Sẽ có trong Phase 2

## 📹 Video Tutorial (Coming Soon)

1. Tìm checkbox
2. Tích vào checkbox
3. Kiểm tra badge
4. Start video
5. Chờ pause
6. Click Continue

---

**TL;DR**: 
1. Tìm checkbox "Enable auto-pause when vehicle detected"
2. TÍCH VÀO
3. Kiểm tra badge "✓ ENABLED"
4. Start video
5. Chờ vehicle detect → Auto-pause
6. Click Continue để tiếp tục

**Nếu vẫn không thấy nút Continue**: Auto-pause chưa bật HOẶC chưa có vehicle nào được detect!
