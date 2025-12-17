# Implementation Plan

- [x] 1. Create core data structures and storage layer



  - Create `VehicleImage` dataclass with all required fields
  - Implement `VehicleImageStorage` class with save, retrieve, and clear methods
  - Add session state initialization for storage
  - _Requirements: 3.1, 3.2, 7.1_

- [ ]* 1.1 Write property test for image storage
  - **Property 3: All counting events save images**



  - **Validates: Requirements 3.1, 3.2**

- [ ] 2. Implement PauseController for video control
  - Create `PauseController` class with pause/resume logic
  - Implement `should_pause()` method with auto-pause mode support
  - Add toggle for auto-pause mode
  - Integrate pause state into session state
  - _Requirements: 1.1, 1.4, 2.1, 2.2, 2.3_

- [ ]* 2.1 Write property test for pause state preservation
  - **Property 1: Pause preserves tracking state**
  - **Validates: Requirements 1.4**




- [ ]* 2.2 Write property test for auto-pause behavior
  - **Property 2: Auto-pause triggers on all counting events**
  - **Validates: Requirements 2.2**

- [ ] 3. Implement ImageProcessor utilities
  - Create `ImageProcessor` class with static methods
  - Implement `crop_vehicle()` with bbox clamping



  - Implement `upscale_if_needed()` with interpolation
  - Implement `prepare_for_display()` with format conversion
  - _Requirements: 5.1, 5.2_

- [ ]* 3.1 Write property test for minimum size constraint
  - **Property 6: Image minimum size constraint**
  - **Validates: Requirements 5.1, 5.2**

- [x] 4. Integrate pause and image capture into video processing loop

  - Modify `app.py` video processing loop to check pause state
  - Add image capture on counting events using `ImageProcessor.crop_vehicle()`
  - Save captured images to `VehicleImageStorage` with metadata
  - Implement pause trigger when counting event occurs (if auto-pause enabled)
  - Update inspector panel to show current pause image
  - _Requirements: 1.1, 1.2, 3.1, 3.2_




- [ ]* 4.1 Write property test for metadata completeness
  - **Property 7: Metadata completeness**
  - **Validates: Requirements 3.2, 5.3**

- [ ] 5. Create pause/resume UI controls
  - Add auto-pause toggle checkbox in sidebar
  - Add pause status indicator in main UI



  - Add "Continue" button that appears when paused
  - Implement button callbacks to control PauseController
  - Update UI to show current vehicle image prominently when paused
  - _Requirements: 1.2, 1.3, 2.1, 2.4, 2.5_

- [ ] 6. Implement image counter display
  - Create counter component showing total and per-class counts
  - Update counter in real-time as images are saved
  - Display counter in both main view and gallery view

  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [ ]* 6.1 Write property test for counter consistency
  - **Property 8: Counter consistency**
  - **Validates: Requirements 7.1, 7.2, 7.4**


- [ ] 7. Create gallery view UI
  - Implement `GalleryView` class with Streamlit rendering
  - Create grid layout with pagination (20 images per page)
  - Display images with thumbnails and metadata
  - Implement chronological ordering by timestamp
  - Add filter/sort options (by class, time)
  - _Requirements: 3.3, 3.4, 3.5_

- [ ]* 7.1 Write property test for chronological ordering
  - **Property 4: Gallery displays chronological order**
  - **Validates: Requirements 3.4**

- [ ] 8. Implement image modal view
  - Create enlarged image view when clicking gallery image
  - Display full metadata in modal

  - Add navigation buttons (Previous/Next)
  - Add download button for individual image
  - _Requirements: 5.4, 5.5_

- [ ] 9. Implement ZIP export functionality
  - Create `export_to_zip()` method in `VehicleImageStorage`

  - Organize images by vehicle class in ZIP structure
  - Generate metadata.csv with all image information
  - Create download button in gallery view
  - Verify storage is preserved after download
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [ ]* 9.1 Write property test for ZIP completeness
  - **Property 5: ZIP contains all images**
  - **Validates: Requirements 4.2, 4.3**



- [ ]* 9.2 Write property test for download preservation
  - **Property 10: Download preserves storage**
  - **Validates: Requirements 4.5**

- [x] 10. Implement clear all functionality


  - Add "Clear All" button in gallery view
  - Implement confirmation dialog before clearing
  - Clear all images from storage and reset counters
  - Display success message after clearing
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 7.5_



- [ ] 11. Implement session cleanup on new video
  - Add automatic cleanup when starting new video processing
  - Clear previous session images before starting new session
  - Reset all counters and pause state
  - _Requirements: 6.5_

- [x]* 11.1 Write property test for session cleanup



  - **Property 9: Session cleanup**
  - **Validates: Requirements 6.5**

- [ ] 12. Add error handling and validation
  - Implement storage limit checks (1000 warning, 2000 hard limit)
  - Add error handling for image crop failures (bbox out of bounds)
  - Add error handling for ZIP creation failures
  - Add error handling for pause state corruption
  - Display user-friendly error messages
  - _Design: Error Handling section_

- [ ] 13. Optimize performance and memory usage
  - Implement image compression (store as JPEG in memory)
  - Add pagination for gallery (lazy loading)
  - Optimize UI updates (batch every 2 frames)
  - Add progress indicator for ZIP creation
  - _Design: Performance Considerations section_

- [ ] 14. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ]* 15. Write integration tests for end-to-end flows
  - Test full pause/resume workflow
  - Test gallery view with multiple images
  - Test ZIP export and download
  - Test session cleanup
  - _Design: Testing Strategy - Integration Tests_

- [ ] 16. Final polish and documentation
  - Add tooltips and help text to UI controls
  - Update README with new feature documentation
  - Add inline code comments
  - Create user guide for pause and review feature
  - _Design: UI/UX Design section_
