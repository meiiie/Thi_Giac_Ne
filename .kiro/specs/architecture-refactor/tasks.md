# Implementation Plan: Architecture Refactoring

## Phase 1: Foundation - Core Infrastructure

- [x] 1. Implement ProcessingStateMachine



  - Create `ProcessingState` enum with all states
  - Implement thread-safe state transitions with locking
  - Add state transition validation logic
  - Implement state data storage and retrieval
  - Add comprehensive logging for all transitions
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [ ]* 1.1 Write unit tests for ProcessingStateMachine
  - Test all valid state transitions
  - Test invalid transitions are rejected
  - Test concurrent transition requests
  - Test state data persistence


  - Test thread safety with multiple threads

- [ ] 2. Implement EventBus
  - Create base `Event` class and event types
  - Implement thread-safe pub/sub mechanism
  - Add event queue for async delivery
  - Implement event processing loop
  - Add error handling for subscriber exceptions
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [ ]* 2.1 Write unit tests for EventBus
  - Test subscribe/unsubscribe functionality
  - Test event delivery to multiple subscribers
  - Test error isolation between subscribers
  - Test event ordering guarantees
  - Test cleanup on shutdown

- [ ] 3. Implement ResourceManager
  - Create resource tracking data structures
  - Implement video capture acquisition/release
  - Add detector/tracker/counter factory methods
  - Implement context manager for resources
  - Add cleanup_all method with proper error handling
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [ ]* 3.1 Write unit tests for ResourceManager
  - Test resource acquisition and release
  - Test cleanup on exceptions
  - Test context manager functionality
  - Test concurrent resource access
  - Test orphaned resource detection

- [ ] 4. Implement SessionManager
  - Create thread-safe wrapper for st.session_state
  - Implement atomic get/set operations
  - Add batch update functionality
  - Implement immutable snapshot method
  - Add default initialization logic
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ]* 4.1 Write unit tests for SessionManager
  - Test thread-safe operations
  - Test atomic batch updates
  - Test snapshot immutability
  - Test concurrent access patterns
  - Test default initialization

## Phase 2: Domain Layer - Business Logic

- [ ] 5. Extract ProcessingPipeline from app.py
  - Create `ProcessingPipeline` class with pure business logic
  - Extract detection, tracking, counting logic
  - Remove all Streamlit dependencies
  - Add proper error handling and logging
  - Make pipeline configurable via dependency injection
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [ ]* 5.1 Write unit tests for ProcessingPipeline
  - Test pipeline with mock dependencies
  - Test error propagation
  - Test frame processing logic
  - Test counting event generation
  - Test pipeline state consistency

- [ ] 6. Implement VideoProcessingService
  - Create background worker thread
  - Implement processing loop with pause/resume
  - Add event emission for frame processing
  - Implement graceful shutdown
  - Add resource cleanup in finally block
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [ ]* 6.1 Write unit tests for VideoProcessingService
  - Test background thread lifecycle
  - Test pause/resume functionality
  - Test stop and cleanup
  - Test event emission
  - Test error handling and recovery

- [ ] 7. Implement pause/resume with state serialization
  - Create `ProcessingState` serializer
  - Save tracker state, counter state, frame position
  - Implement state restoration logic
  - Add validation for restored state
  - Test multiple pause/resume cycles
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [ ]* 7.1 Write integration tests for pause/resume
  - Test state preservation across pause/resume
  - Test tracking continuity
  - Test counting accuracy
  - Test multiple pause/resume cycles
  - Test edge cases (pause at frame 0, last frame)

## Phase 3: Application Layer - Orchestration

- [ ] 8. Implement VideoProcessingController
  - Create controller with all dependencies injected
  - Implement start/pause/resume/stop use cases
  - Setup event handlers for all event types
  - Add session state management
  - Implement error handling and recovery
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [ ]* 8.1 Write unit tests for VideoProcessingController
  - Test use case orchestration
  - Test event handler logic
  - Test session state updates
  - Test error scenarios
  - Test dependency coordination

- [ ] 9. Implement graceful error handling
  - Add error state transitions
  - Implement retry mechanism with exponential backoff
  - Add error recovery strategies
  - Implement resource cleanup on errors
  - Add detailed error logging and reporting
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [ ]* 9.1 Write tests for error handling
  - Test error state transitions
  - Test retry mechanism
  - Test resource cleanup on errors
  - Test error recovery
  - Test error reporting

- [ ] 10. Implement observability and monitoring
  - Add metrics emission (FPS, latency, queue size)
  - Implement structured logging
  - Add performance monitoring
  - Create debug trace functionality
  - Add health check endpoint
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

- [ ]* 10.1 Write tests for observability
  - Test metrics collection
  - Test log output format
  - Test performance monitoring
  - Test trace functionality

## Phase 4: Presentation Layer - UI Refactoring

- [ ] 11. Refactor Streamlit UI to use controller
  - Remove processing logic from UI
  - Use controller for all operations
  - Subscribe to events for UI updates
  - Implement reactive UI based on state machine
  - Remove direct session_state access
  - _Requirements: 6.1, 6.2, 6.3_

- [ ]* 11.1 Write UI integration tests
  - Test UI responds to events
  - Test button actions trigger controller
  - Test state-based UI rendering
  - Test error display

- [ ] 12. Implement non-blocking UI updates
  - Use st.empty() placeholders for dynamic content
  - Batch UI updates to reduce reruns
  - Implement progress indicators
  - Add loading states
  - Optimize rendering performance
  - _Requirements: 2.2, 2.3, 2.4_

- [ ] 13. Add UI controls for new architecture
  - Add state indicator (IDLE/PROCESSING/PAUSED/ERROR)
  - Update pause/resume buttons based on state
  - Add error display with retry button
  - Show processing metrics (FPS, frames processed)
  - Add debug panel for developers
  - _Requirements: 7.2, 9.1, 9.2_

## Phase 5: Migration and Cleanup

- [ ] 14. Create migration utilities
  - Add backward compatibility layer
  - Create data migration scripts
  - Implement feature flags for gradual rollout
  - Add rollback mechanism
  - _Design: Migration Strategy_

- [ ] 15. Migrate existing features to new architecture
  - Migrate pause/review feature
  - Migrate gallery view
  - Migrate image storage
  - Update all event handlers
  - Test feature parity
  - _Design: Migration Strategy_

- [ ] 16. Remove old code and cleanup
  - Delete deprecated code
  - Remove backward compatibility layer
  - Update all imports
  - Clean up unused dependencies
  - _Design: Migration Strategy_

- [ ] 17. Update documentation
  - Update README with new architecture
  - Create architecture decision records (ADRs)
  - Add developer guide
  - Update API documentation
  - Create troubleshooting guide
  - _Requirements: All_

## Phase 6: Testing and Optimization

- [ ] 18. Comprehensive integration testing
  - Test full video processing pipeline
  - Test all state transitions
  - Test concurrent operations
  - Test error scenarios
  - Test resource cleanup
  - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5_

- [ ]* 18.1 Write end-to-end tests
  - Test complete user workflows
  - Test pause/resume scenarios
  - Test error recovery
  - Test resource management
  - Test performance under load

- [ ] 19. Performance optimization
  - Profile event bus performance
  - Optimize state machine locking
  - Tune background processing
  - Optimize resource pooling
  - Add caching where appropriate
  - _Design: Performance Considerations_

- [ ]* 19.1 Write performance tests
  - Benchmark event bus throughput
  - Measure state transition latency
  - Test processing FPS
  - Measure memory usage
  - Test scalability

- [ ] 20. Security and reliability hardening
  - Add input validation
  - Implement rate limiting
  - Add circuit breakers
  - Implement health checks
  - Add monitoring alerts
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

## Phase 7: Final Validation

- [ ] 21. User acceptance testing
  - Test with real videos
  - Verify counting accuracy
  - Test pause/resume functionality
  - Verify error handling
  - Collect user feedback
  - _Requirements: All_

- [ ] 22. Performance validation
  - Measure FPS improvement
  - Verify memory usage reduction
  - Test UI responsiveness
  - Validate resource cleanup
  - Compare with old implementation
  - _Design: Performance Considerations_

- [ ] 23. Documentation review and finalization
  - Review all documentation
  - Add missing sections
  - Update examples
  - Create video tutorials
  - Publish release notes
  - _Requirements: All_

