# Design Document: Architecture Refactoring

## Overview

Refactor toàn bộ kiến trúc hệ thống Traffic Counter từ monolithic Streamlit app sang Clean Architecture với Event-Driven pattern, State Machine, và Background Processing. Giải quyết các vấn đề: Streamlit state management anti-pattern, tight coupling, synchronous blocking, memory leaks, và race conditions.

## Architecture

### High-Level Architecture (Clean Architecture)

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Streamlit   │  │   CLI App    │  │   REST API   │          │
│  │     UI       │  │   (Future)   │  │   (Future)   │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                   │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          └──────────────────┴──────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Video Processing Controller                  │  │
│  │  (Orchestrates use cases, manages state machine)         │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Session    │  │    Event     │  │   Resource   │          │
│  │   Manager    │  │     Bus      │  │   Manager    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     DOMAIN LAYER                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    State     │  │  Processing  │  │   Counting   │          │
│  │   Machine    │  │   Pipeline   │  │    Logic     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Tracking   │  │  Detection   │  │    Storage   │          │
│  │    Logic     │  │    Logic     │  │    Logic     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    Video     │  │     YOLO     │  │   Storage    │          │
│  │   Capture    │  │    Model     │  │   Adapter    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

### State Machine Design

```
                    ┌──────────┐
                    │   IDLE   │
                    └────┬─────┘
                         │ start()
                         ▼
                    ┌──────────┐
              ┌────▶│PROCESSING│◀────┐
              │     └────┬─────┘     │
              │          │           │
              │  pause() │ resume()  │
              │          ▼           │
              │     ┌──────────┐    │
              │     │  PAUSED  │────┘
              │     └────┬─────┘
              │          │
              │  stop()  │ stop()
              │          ▼
              │     ┌──────────┐
              └─────│ STOPPED  │
                    └────┬─────┘
                         │ error()
                         ▼
                    ┌──────────┐
                    │  ERROR   │
                    └────┬─────┘
                         │ reset()
                         ▼
                    ┌──────────┐
                    │   IDLE   │
                    └──────────┘
```

### Event-Driven Communication

```
┌─────────────────────────────────────────────────────────────┐
│                        Event Bus                             │
│  (Pub/Sub pattern for decoupled communication)              │
└─────────────────────────────────────────────────────────────┘
         │                    │                    │
         │ StateChanged       │ FrameProcessed     │ CountingEvent
         ▼                    ▼                    ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  UI Handler  │    │ Metrics      │    │   Storage    │
│              │    │ Collector    │    │   Handler    │
└──────────────┘    └──────────────┘    └──────────────┘
```

## Components and Interfaces

### 1. ProcessingStateMachine

**Purpose**: Quản lý lifecycle và state transitions của video processing

```python
from enum import Enum
from typing import Optional, Callable
from threading import Lock

class ProcessingState(Enum):
    IDLE = "idle"
    PROCESSING = "processing"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"

class ProcessingStateMachine:
    """
    Thread-safe state machine for video processing lifecycle.
    
    Implements state pattern with validation and event emission.
    """
    
    def __init__(self, event_bus: 'EventBus'):
        self._state: ProcessingState = ProcessingState.IDLE
        self._lock: Lock = Lock()
        self._event_bus: EventBus = event_bus
        self._state_data: Dict[str, Any] = {}
        
    def transition_to(self, new_state: ProcessingState, data: Optional[Dict] = None) -> bool:
        """
        Attempt state transition with validation.
        
        Returns:
            True if transition successful, False otherwise
        """
        with self._lock:
            if not self._is_valid_transition(self._state, new_state):
                logger.error(f"Invalid transition: {self._state} -> {new_state}")
                return False
            
            old_state = self._state
            self._state = new_state
            if data:
                self._state_data.update(data)
            
            # Emit state changed event
            self._event_bus.publish(StateChangedEvent(
                old_state=old_state,
                new_state=new_state,
                data=self._state_data.copy()
            ))
            
            logger.info(f"State transition: {old_state} -> {new_state}")
            return True
    
    def get_state(self) -> ProcessingState:
        """Get current state (thread-safe)."""
        with self._lock:
            return self._state
    
    def get_state_data(self) -> Dict[str, Any]:
        """Get copy of state data (thread-safe)."""
        with self._lock:
            return self._state_data.copy()
    
    @staticmethod
    def _is_valid_transition(from_state: ProcessingState, to_state: ProcessingState) -> bool:
        """Validate state transition."""
        valid_transitions = {
            ProcessingState.IDLE: {ProcessingState.PROCESSING},
            ProcessingState.PROCESSING: {ProcessingState.PAUSED, ProcessingState.STOPPED, ProcessingState.ERROR},
            ProcessingState.PAUSED: {ProcessingState.PROCESSING, ProcessingState.STOPPED, ProcessingState.ERROR},
            ProcessingState.STOPPED: {ProcessingState.IDLE},
            ProcessingState.ERROR: {ProcessingState.IDLE}
        }
        return to_state in valid_transitions.get(from_state, set())
```

### 2. EventBus

**Purpose**: Pub/Sub system để decouple components

```python
from dataclasses import dataclass
from typing import Callable, List, Any
from threading import Lock
from queue import Queue
import logging

@dataclass
class Event:
    """Base event class."""
    event_type: str
    data: Dict[str, Any]
    timestamp: float

class EventBus:
    """
    Thread-safe event bus for pub/sub communication.
    
    Implements observer pattern with async event delivery.
    """
    
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._lock: Lock = Lock()
        self._event_queue: Queue = Queue()
        self._running: bool = False
        
    def subscribe(self, event_type: str, handler: Callable[[Event], None]) -> None:
        """Subscribe to event type."""
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(handler)
            logger.debug(f"Subscribed to {event_type}: {handler.__name__}")
    
    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        """Unsubscribe from event type."""
        with self._lock:
            if event_type in self._subscribers:
                self._subscribers[event_type].remove(handler)
    
    def publish(self, event: Event) -> None:
        """Publish event to all subscribers."""
        self._event_queue.put(event)
    
    def start(self) -> None:
        """Start event processing loop."""
        self._running = True
        threading.Thread(target=self._process_events, daemon=True).start()
    
    def stop(self) -> None:
        """Stop event processing."""
        self._running = False
    
    def _process_events(self) -> None:
        """Process events from queue."""
        while self._running:
            try:
                event = self._event_queue.get(timeout=0.1)
                self._deliver_event(event)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing event: {e}")
    
    def _deliver_event(self, event: Event) -> None:
        """Deliver event to subscribers."""
        with self._lock:
            handlers = self._subscribers.get(event.event_type, [])
        
        for handler in handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Error in event handler {handler.__name__}: {e}")
```

### 3. VideoProcessingService

**Purpose**: Background service xử lý video

```python
from threading import Thread, Event as ThreadEvent
from typing import Optional
import cv2

class VideoProcessingService:
    """
    Background service for video processing.
    
    Runs in separate thread, emits events for UI updates.
    """
    
    def __init__(
        self,
        event_bus: EventBus,
        state_machine: ProcessingStateMachine,
        resource_manager: 'ResourceManager'
    ):
        self._event_bus = event_bus
        self._state_machine = state_machine
        self._resource_manager = resource_manager
        self._worker_thread: Optional[Thread] = None
        self._stop_event: ThreadEvent = ThreadEvent()
        self._pause_event: ThreadEvent = ThreadEvent()
        
    def start_processing(self, video_path: str, config: Dict) -> None:
        """Start video processing in background thread."""
        if self._worker_thread and self._worker_thread.is_alive():
            raise RuntimeError("Processing already running")
        
        self._stop_event.clear()
        self._pause_event.set()  # Not paused initially
        
        self._worker_thread = Thread(
            target=self._processing_loop,
            args=(video_path, config),
            daemon=True
        )
        self._worker_thread.start()
        
        self._state_machine.transition_to(ProcessingState.PROCESSING)
    
    def pause(self) -> None:
        """Pause processing."""
        self._pause_event.clear()
        self._state_machine.transition_to(ProcessingState.PAUSED)
    
    def resume(self) -> None:
        """Resume processing."""
        self._pause_event.set()
        self._state_machine.transition_to(ProcessingState.PROCESSING)
    
    def stop(self) -> None:
        """Stop processing."""
        self._stop_event.set()
        if self._worker_thread:
            self._worker_thread.join(timeout=5.0)
        self._state_machine.transition_to(ProcessingState.STOPPED)
    
    def _processing_loop(self, video_path: str, config: Dict) -> None:
        """Main processing loop (runs in background thread)."""
        cap = None
        try:
            # Acquire resources
            cap = self._resource_manager.acquire_video_capture(video_path)
            detector = self._resource_manager.get_detector()
            tracker = self._resource_manager.get_tracker()
            counter = self._resource_manager.get_counter()
            
            frame_count = 0
            
            while not self._stop_event.is_set():
                # Wait if paused
                self._pause_event.wait()
                
                # Read frame
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Process frame
                detections, tracks = detector.detect_with_tracking(frame, tracker)
                updates = counter.update(tracks)
                
                # Emit events
                self._event_bus.publish(FrameProcessedEvent(
                    frame_number=frame_count,
                    frame=frame,
                    detections=detections,
                    tracks=tracks,
                    counts=updates
                ))
                
                if updates.get('current_events'):
                    self._event_bus.publish(CountingEvent(
                        events=updates['current_events']
                    ))
            
            # Processing complete
            self._event_bus.publish(ProcessingCompleteEvent(
                total_frames=frame_count
            ))
            
        except Exception as e:
            logger.error(f"Processing error: {e}", exc_info=True)
            self._state_machine.transition_to(ProcessingState.ERROR, {'error': str(e)})
            self._event_bus.publish(ProcessingErrorEvent(error=str(e)))
            
        finally:
            # Cleanup resources
            if cap:
                self._resource_manager.release_video_capture(cap)
```

### 4. ResourceManager

**Purpose**: Quản lý lifecycle của resources

```python
from contextlib import contextmanager
from typing import Dict, Any
import cv2

class ResourceManager:
    """
    Manages lifecycle of resources (video captures, models, etc).
    
    Ensures proper cleanup and prevents leaks.
    """
    
    def __init__(self):
        self._video_captures: Dict[str, cv2.VideoCapture] = {}
        self._detector: Optional[YOLODetector] = None
        self._lock: Lock = Lock()
        
    def acquire_video_capture(self, video_path: str) -> cv2.VideoCapture:
        """Acquire video capture resource."""
        with self._lock:
            if video_path in self._video_captures:
                raise RuntimeError(f"Video capture already exists: {video_path}")
            
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise RuntimeError(f"Failed to open video: {video_path}")
            
            self._video_captures[video_path] = cap
            logger.info(f"Acquired video capture: {video_path}")
            return cap
    
    def release_video_capture(self, cap: cv2.VideoCapture) -> None:
        """Release video capture resource."""
        with self._lock:
            # Find and remove
            for path, capture in list(self._video_captures.items()):
                if capture is cap:
                    capture.release()
                    del self._video_captures[path]
                    logger.info(f"Released video capture: {path}")
                    return
    
    def get_detector(self) -> YOLODetector:
        """Get or create detector (singleton)."""
        if self._detector is None:
            self._detector = YOLODetector(model_path="yolo11n.pt")
        return self._detector
    
    def get_tracker(self) -> SimpleTracker:
        """Create new tracker instance."""
        return SimpleTracker()
    
    def get_counter(self) -> TrafficCounter:
        """Create new counter instance."""
        return TrafficCounter(regions=[], classes=[])
    
    def cleanup_all(self) -> None:
        """Cleanup all resources."""
        with self._lock:
            for cap in self._video_captures.values():
                cap.release()
            self._video_captures.clear()
            logger.info("Cleaned up all resources")
    
    @contextmanager
    def video_capture_context(self, video_path: str):
        """Context manager for video capture."""
        cap = self.acquire_video_capture(video_path)
        try:
            yield cap
        finally:
            self.release_video_capture(cap)
```

### 5. SessionManager

**Purpose**: Thread-safe Streamlit session state management

```python
from threading import Lock
from typing import Any, Optional
import streamlit as st

class SessionManager:
    """
    Thread-safe wrapper for Streamlit session state.
    
    Provides atomic operations and immutable snapshots.
    """
    
    def __init__(self):
        self._lock: Lock = Lock()
        
    def get(self, key: str, default: Any = None) -> Any:
        """Get value from session state (thread-safe)."""
        with self._lock:
            return st.session_state.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set value in session state (thread-safe)."""
        with self._lock:
            st.session_state[key] = value
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Atomic batch update."""
        with self._lock:
            for key, value in updates.items():
                st.session_state[key] = value
    
    def get_snapshot(self) -> Dict[str, Any]:
        """Get immutable snapshot of session state."""
        with self._lock:
            return dict(st.session_state)
    
    def initialize_defaults(self, defaults: Dict[str, Any]) -> None:
        """Initialize default values if not exist."""
        with self._lock:
            for key, value in defaults.items():
                if key not in st.session_state:
                    st.session_state[key] = value
```

### 6. VideoProcessingController

**Purpose**: Application layer orchestrator

```python
class VideoProcessingController:
    """
    Application layer controller for video processing.
    
    Orchestrates use cases and coordinates between layers.
    """
    
    def __init__(
        self,
        event_bus: EventBus,
        state_machine: ProcessingStateMachine,
        processing_service: VideoProcessingService,
        session_manager: SessionManager,
        resource_manager: ResourceManager
    ):
        self._event_bus = event_bus
        self._state_machine = state_machine
        self._processing_service = processing_service
        self._session_manager = session_manager
        self._resource_manager = resource_manager
        
        # Subscribe to events
        self._setup_event_handlers()
    
    def start_video_processing(self, video_path: str, config: Dict) -> None:
        """Start video processing use case."""
        current_state = self._state_machine.get_state()
        if current_state != ProcessingState.IDLE:
            raise RuntimeError(f"Cannot start from state: {current_state}")
        
        # Initialize session
        self._session_manager.update({
            'video_path': video_path,
            'config': config,
            'frame_count': 0,
            'event_history': []
        })
        
        # Start processing
        self._processing_service.start_processing(video_path, config)
    
    def pause_processing(self) -> None:
        """Pause video processing use case."""
        self._processing_service.pause()
    
    def resume_processing(self) -> None:
        """Resume video processing use case."""
        self._processing_service.resume()
    
    def stop_processing(self) -> None:
        """Stop video processing use case."""
        self._processing_service.stop()
        self._resource_manager.cleanup_all()
    
    def _setup_event_handlers(self) -> None:
        """Setup event handlers."""
        self._event_bus.subscribe('frame_processed', self._on_frame_processed)
        self._event_bus.subscribe('counting_event', self._on_counting_event)
        self._event_bus.subscribe('processing_complete', self._on_processing_complete)
        self._event_bus.subscribe('processing_error', self._on_processing_error)
    
    def _on_frame_processed(self, event: Event) -> None:
        """Handle frame processed event."""
        frame_count = self._session_manager.get('frame_count', 0)
        self._session_manager.set('frame_count', frame_count + 1)
        self._session_manager.set('latest_frame', event.data['frame'])
    
    def _on_counting_event(self, event: Event) -> None:
        """Handle counting event."""
        history = self._session_manager.get('event_history', [])
        history.insert(0, event.data)
        if len(history) > 20:
            history.pop()
        self._session_manager.set('event_history', history)
    
    def _on_processing_complete(self, event: Event) -> None:
        """Handle processing complete."""
        self._state_machine.transition_to(ProcessingState.STOPPED)
    
    def _on_processing_error(self, event: Event) -> None:
        """Handle processing error."""
        self._session_manager.set('error_message', event.data['error'])
```

## Data Models

### Event Types

```python
@dataclass
class StateChangedEvent(Event):
    old_state: ProcessingState
    new_state: ProcessingState
    data: Dict[str, Any]

@dataclass
class FrameProcessedEvent(Event):
    frame_number: int
    frame: np.ndarray
    detections: List[Dict]
    tracks: List[Dict]
    counts: Dict

@dataclass
class CountingEvent(Event):
    events: List[Dict]

@dataclass
class ProcessingCompleteEvent(Event):
    total_frames: int

@dataclass
class ProcessingErrorEvent(Event):
    error: str
```

## Testing Strategy

### Unit Tests

1. **State Machine Tests**
   - Test all valid transitions
   - Test invalid transitions are rejected
   - Test concurrent transition requests
   - Test state data persistence

2. **Event Bus Tests**
   - Test pub/sub functionality
   - Test multiple subscribers
   - Test error handling in subscribers
   - Test event ordering

3. **Resource Manager Tests**
   - Test resource acquisition/release
   - Test cleanup on errors
   - Test context manager
   - Test concurrent access

### Integration Tests

1. **End-to-End Processing**
   - Test full video processing pipeline
   - Test pause/resume functionality
   - Test error recovery
   - Test resource cleanup

2. **Concurrency Tests**
   - Test multiple simultaneous operations
   - Test race conditions
   - Test deadlock scenarios

## Migration Strategy

### Phase 1: Infrastructure Setup
- Create new architecture components
- Setup event bus and state machine
- Implement resource manager
- Add comprehensive tests

### Phase 2: Gradual Migration
- Extract business logic from UI
- Migrate to background processing
- Update UI to use events
- Maintain backward compatibility

### Phase 3: Cleanup
- Remove old code
- Update documentation
- Performance optimization
- Final testing

## Performance Considerations

1. **Event Bus**: Use queue with bounded size to prevent memory issues
2. **State Machine**: Lock-free reads where possible
3. **Background Processing**: Configurable frame skip for performance
4. **Resource Management**: Pool resources for reuse

## Future Enhancements

1. **Multi-video Processing**: Process multiple videos concurrently
2. **Distributed Processing**: Scale across multiple machines
3. **Real-time Streaming**: Support live video streams
4. **Advanced Monitoring**: Prometheus metrics, distributed tracing

