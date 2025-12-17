# Architecture Refactoring Spec

## 🎯 Mục Tiêu

Refactor toàn bộ kiến trúc hệ thống Traffic Counter để giải quyết **5 vấn đề nghiêm trọng**:

1. **Streamlit State Management Anti-Pattern** - Video processing bị block UI
2. **Tight Coupling** - UI, business logic, infrastructure lẫn lộn
3. **Synchronous Processing** - Blocking operations trong async framework
4. **Memory Leaks** - Resources không được cleanup đúng cách
5. **Race Conditions** - Session state bị corrupt do concurrent access

## 📋 Tài Liệu

- **[requirements.md](./requirements.md)** - 10 requirements với 50 acceptance criteria
- **[design.md](./design.md)** - Kiến trúc chi tiết với code examples
- **[tasks.md](./tasks.md)** - 23 tasks chia thành 7 phases

## 🏗️ Kiến Trúc Mới

### Clean Architecture (4 Layers)

```
┌─────────────────────────────────────┐
│   PRESENTATION (Streamlit UI)       │  ← Chỉ render, không xử lý logic
├─────────────────────────────────────┤
│   APPLICATION (Controller)          │  ← Orchestrate use cases
├─────────────────────────────────────┤
│   DOMAIN (Business Logic)           │  ← Pure logic, no dependencies
├─────────────────────────────────────┤
│   INFRASTRUCTURE (Video, YOLO)      │  ← External dependencies
└─────────────────────────────────────┘
```

### Key Components

1. **ProcessingStateMachine** - Quản lý lifecycle với 5 states
2. **EventBus** - Pub/Sub để decouple components
3. **VideoProcessingService** - Background worker thread
4. **ResourceManager** - Quản lý resources với context managers
5. **SessionManager** - Thread-safe Streamlit state wrapper
6. **VideoProcessingController** - Application layer orchestrator

## 🚀 Lợi Ích

### Trước Refactoring ❌

```python
# ❌ ANTI-PATTERN: Processing trong UI thread
while cap.isOpened():
    ret, frame = cap.read()  # BLOCKS UI
    # ... heavy processing ...
    st_frame.image(vis_frame)  # UI update trong loop
```

**Vấn đề:**
- UI bị freeze khi processing
- Không thể pause/resume đúng cách
- Memory leaks khi exception
- Race conditions trong session_state

### Sau Refactoring ✅

```python
# ✅ CORRECT: Background processing + Event-driven UI
controller.start_video_processing(video_path, config)

# UI subscribes to events
@event_bus.subscribe('frame_processed')
def update_ui(event):
    st_frame.image(event.data['frame'])
```

**Lợi ích:**
- UI luôn responsive
- Pause/resume hoạt động hoàn hảo
- Tự động cleanup resources
- Thread-safe state management
- Dễ test và maintain

## 📊 So Sánh

| Aspect | Before | After |
|--------|--------|-------|
| **UI Responsiveness** | Blocked | Always responsive |
| **Pause/Resume** | Broken | Perfect |
| **Memory Leaks** | Yes | No |
| **Race Conditions** | Yes | No |
| **Testability** | Hard | Easy |
| **Code Coupling** | High | Low |
| **Maintainability** | Poor | Excellent |

## 🔄 Migration Strategy

### Phase 1: Foundation (Tasks 1-4)
Tạo core infrastructure: State Machine, Event Bus, Resource Manager, Session Manager

### Phase 2: Domain Layer (Tasks 5-7)
Extract business logic, implement background processing, add pause/resume

### Phase 3: Application Layer (Tasks 8-10)
Create controller, add error handling, implement monitoring

### Phase 4: Presentation Layer (Tasks 11-13)
Refactor UI to use controller, make UI reactive

### Phase 5: Migration (Tasks 14-17)
Migrate existing features, cleanup old code, update docs

### Phase 6: Testing (Tasks 18-20)
Comprehensive testing, optimization, hardening

### Phase 7: Validation (Tasks 21-23)
UAT, performance validation, final documentation

## 🎓 Best Practices Applied

### From OpenAI
- Event-driven architecture
- Async processing patterns
- Graceful degradation

### From Anthropic (Claude)
- Clean Architecture
- Dependency Injection
- Immutable state

### From Google DeepMind
- State Machine pattern
- Resource lifecycle management
- Observable systems

### From Industry Standards
- SOLID principles
- Design patterns (Observer, State, Factory)
- Thread-safe programming
- Context managers for resources

## 🧪 Testing Strategy

### Unit Tests (Tasks marked with *)
- State Machine: 5 test suites
- Event Bus: 5 test suites
- Resource Manager: 5 test suites
- Session Manager: 5 test suites
- All business logic: 10+ test suites

### Integration Tests
- End-to-end processing pipeline
- Pause/resume scenarios
- Error recovery
- Resource cleanup
- Concurrent operations

### Performance Tests
- Event bus throughput
- State transition latency
- Processing FPS
- Memory usage
- Scalability

## 📈 Expected Improvements

- **UI Responsiveness**: 100% (từ blocked → always responsive)
- **Pause/Resume Accuracy**: 100% (từ broken → perfect)
- **Memory Leaks**: 0 (từ multiple leaks → zero leaks)
- **Code Testability**: +500% (từ hard → easy)
- **Maintainability**: +300% (từ monolithic → clean architecture)

## 🚦 Getting Started

1. **Review Requirements**: Đọc `requirements.md` để hiểu 10 requirements
2. **Study Design**: Đọc `design.md` để hiểu kiến trúc chi tiết
3. **Follow Tasks**: Implement theo `tasks.md` từ Phase 1 → Phase 7
4. **Run Tests**: Chạy tests sau mỗi task để đảm bảo quality
5. **Validate**: UAT và performance testing ở Phase 7

## 📞 Support

Nếu có câu hỏi về:
- **Architecture**: Xem `design.md` section "Architecture"
- **Components**: Xem `design.md` section "Components and Interfaces"
- **Testing**: Xem `design.md` section "Testing Strategy"
- **Migration**: Xem `design.md` section "Migration Strategy"

## ⚠️ Important Notes

1. **Không skip phases** - Mỗi phase build trên phase trước
2. **Chạy tests** - Mỗi task có tests tương ứng
3. **Review code** - Follow clean code principles
4. **Document changes** - Update docs khi thay đổi
5. **Backward compatibility** - Maintain trong Phase 5

## 🎉 Success Criteria

Refactoring thành công khi:
- ✅ Tất cả 50 acceptance criteria pass
- ✅ Tất cả unit tests pass (>90% coverage)
- ✅ Tất cả integration tests pass
- ✅ Performance tests meet targets
- ✅ UAT successful
- ✅ Zero memory leaks
- ✅ Zero race conditions
- ✅ Documentation complete

---

**Ready to start?** Begin with Phase 1, Task 1: Implement ProcessingStateMachine! 🚀

