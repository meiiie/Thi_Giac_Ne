# Requirements Document: Architecture Refactoring

## Introduction

Refactor hệ thống Traffic Counter để giải quyết các vấn đề kiến trúc nghiêm trọng liên quan đến Streamlit state management, tight coupling, synchronous processing, memory leaks, và race conditions. Mục tiêu là xây dựng một kiến trúc clean, scalable, testable theo chuẩn của OpenAI, Anthropic, và Google DeepMind.

## Glossary

- **System**: Hệ thống đếm xe giao thông (Traffic Counter System)
- **Video Processor**: Service xử lý video trong background thread
- **State Machine**: Máy trạng thái quản lý lifecycle của video processing
- **Event Bus**: Hệ thống pub/sub để decouple components
- **Session Manager**: Quản lý Streamlit session state thread-safe
- **Resource Manager**: Quản lý lifecycle của resources (video capture, models)
- **Processing State**: Trạng thái xử lý video (IDLE, PROCESSING, PAUSED, STOPPED, ERROR)

## Requirements

### Requirement 1: State Machine Architecture

**User Story:** Là developer, tôi muốn video processing được quản lý bởi state machine rõ ràng, để tránh race conditions và state corruption.

#### Acceptance Criteria

1. WHEN the System initializes THEN the System SHALL create a state machine with states: IDLE, PROCESSING, PAUSED, STOPPED, ERROR
2. WHEN a state transition occurs THEN the System SHALL validate the transition is allowed before executing
3. WHEN an invalid transition is attempted THEN the System SHALL log error and maintain current state
4. WHEN the state changes THEN the System SHALL emit events to notify all subscribers
5. WHEN multiple state changes are requested concurrently THEN the System SHALL process them sequentially with proper locking

### Requirement 2: Background Video Processing

**User Story:** Là user, tôi muốn video processing chạy trong background thread, để UI không bị block và responsive.

#### Acceptance Criteria

1. WHEN video processing starts THEN the System SHALL create a background worker thread
2. WHEN processing in background THEN the System SHALL not block the Streamlit UI thread
3. WHEN processing frames THEN the System SHALL emit progress events to update UI
4. WHEN user interacts with UI THEN the System SHALL respond immediately without waiting for frame processing
5. WHEN processing completes or errors THEN the System SHALL cleanup the background thread properly

### Requirement 3: Resource Lifecycle Management

**User Story:** Là developer, tôi muốn tất cả resources được quản lý đúng cách, để tránh memory leaks và file handle leaks.

#### Acceptance Criteria

1. WHEN a resource is acquired THEN the System SHALL register it with Resource Manager
2. WHEN processing completes THEN the System SHALL release all acquired resources
3. WHEN an exception occurs THEN the System SHALL ensure all resources are released via context managers
4. WHEN the System restarts THEN the System SHALL cleanup any orphaned resources from previous sessions
5. WHEN multiple video captures exist THEN the System SHALL track and manage each independently

### Requirement 4: Event-Driven Communication

**User Story:** Là developer, tôi muốn components giao tiếp qua events, để giảm coupling và tăng testability.

#### Acceptance Criteria

1. WHEN a component needs to communicate THEN the System SHALL use Event Bus instead of direct calls
2. WHEN an event is published THEN the System SHALL deliver it to all registered subscribers
3. WHEN a subscriber processes event THEN the System SHALL handle exceptions without affecting other subscribers
4. WHEN events are emitted rapidly THEN the System SHALL queue and process them in order
5. WHEN the System shuts down THEN the System SHALL flush all pending events before cleanup

### Requirement 5: Thread-Safe Session State

**User Story:** Là developer, tôi muốn session state được quản lý thread-safe, để tránh race conditions.

#### Acceptance Criteria

1. WHEN multiple threads access session state THEN the System SHALL use locks to ensure atomicity
2. WHEN state is updated THEN the System SHALL use immutable data structures where possible
3. WHEN reading state THEN the System SHALL provide consistent snapshots
4. WHEN writing state THEN the System SHALL validate data before committing
5. WHEN state corruption is detected THEN the System SHALL reset to last known good state

### Requirement 6: Separation of Concerns

**User Story:** Là developer, tôi muốn UI, business logic, và infrastructure được tách biệt rõ ràng, để dễ test và maintain.

#### Acceptance Criteria

1. WHEN implementing features THEN the System SHALL follow Clean Architecture layers
2. WHEN UI needs data THEN the System SHALL call Application Layer, not Domain Layer directly
3. WHEN business logic executes THEN the System SHALL not depend on UI framework
4. WHEN testing THEN the System SHALL allow mocking infrastructure without changing business logic
5. WHEN adding new features THEN the System SHALL not require changes across all layers

### Requirement 7: Graceful Error Handling

**User Story:** Là user, tôi muốn hệ thống xử lý lỗi gracefully, để không bị crash và có thể recover.

#### Acceptance Criteria

1. WHEN an error occurs THEN the System SHALL transition to ERROR state
2. WHEN in ERROR state THEN the System SHALL display clear error message to user
3. WHEN error is recoverable THEN the System SHALL provide retry mechanism
4. WHEN error is fatal THEN the System SHALL cleanup resources and reset to IDLE state
5. WHEN errors occur repeatedly THEN the System SHALL implement exponential backoff

### Requirement 8: Pause/Resume with State Preservation

**User Story:** Là user, tôi muốn pause/resume video mà không mất tracking state, để đảm bảo counting accuracy.

#### Acceptance Criteria

1. WHEN video is paused THEN the System SHALL serialize current processing state
2. WHEN video is resumed THEN the System SHALL restore exact processing state
3. WHEN paused THEN the System SHALL maintain tracker state, counter state, and frame position
4. WHEN resumed THEN the System SHALL continue from exact frame where paused
5. WHEN pause/resume multiple times THEN the System SHALL maintain state consistency

### Requirement 9: Observable Processing Pipeline

**User Story:** Là developer, tôi muốn monitor processing pipeline, để debug và optimize performance.

#### Acceptance Criteria

1. WHEN processing frames THEN the System SHALL emit metrics (FPS, latency, queue size)
2. WHEN state changes THEN the System SHALL log transitions with timestamps
3. WHEN errors occur THEN the System SHALL log full context and stack traces
4. WHEN performance degrades THEN the System SHALL emit warnings
5. WHEN debugging THEN the System SHALL provide detailed trace logs

### Requirement 10: Testable Architecture

**User Story:** Là developer, tôi muốn architecture dễ test, để đảm bảo quality và prevent regressions.

#### Acceptance Criteria

1. WHEN writing tests THEN the System SHALL allow dependency injection
2. WHEN testing business logic THEN the System SHALL not require Streamlit runtime
3. WHEN testing state machine THEN the System SHALL allow simulating state transitions
4. WHEN testing event bus THEN the System SHALL allow inspecting published events
5. WHEN testing async code THEN the System SHALL provide synchronous test utilities

