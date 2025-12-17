# Auto-Pause Flow Diagram

## 🎬 Complete Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER ENABLES AUTO-PAUSE                       │
│  ☑️ Auto-pause when vehicle detected          ✓ ON             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    VIDEO PROCESSING STARTS                       │
│  [▶️ Start Counting] clicked                                    │
│  - Initialize detector, tracker, counter                        │
│  - Open video capture                                           │
│  - Start processing loop                                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  PROCESSING     │
                    │  LOOP           │
                    └─────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FRAME PROCESSING                            │
│  1. Read frame from video                                       │
│  2. YOLO detection → detections[]                               │
│  3. Tracker update → tracks[]                                   │
│  4. Counter update → counting events                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Vehicle        │
                    │  Detected?      │
                    └─────────────────┘
                         │         │
                    NO   │         │   YES
                         │         │
                         │         ▼
                         │   ┌─────────────────────────────────┐
                         │   │  COUNTING EVENT TRIGGERED       │
                         │   │  - Crop vehicle image           │
                         │   │  - Save to storage              │
                         │   │  - Update Inspector panel       │
                         │   │  - Add to event_history         │
                         │   └─────────────────────────────────┘
                         │                 │
                         │                 ▼
                         │   ┌─────────────────────────────────┐
                         │   │  CHECK AUTO-PAUSE               │
                         │   │  pause_ctrl.should_pause(True)  │
                         │   └─────────────────────────────────┘
                         │                 │
                         │                 ▼
                         │   ┌─────────────────────────────────┐
                         │   │  PAUSE VIDEO                    │
                         │   │  - pause_ctrl.pause(frame_num)  │
                         │   │  - Store last_vis_frame         │
                         │   │  - Break processing loop        │
                         │   └─────────────────────────────────┘
                         │                 │
                         │                 ▼
                         │   ┌─────────────────────────────────┐
                         │   │  DISPLAY PAUSED STATE           │
                         │   │  - Show last frame              │
                         │   │  - Show pause message           │
                         │   │  - Show Continue button         │
                         │   │  - Show vehicle in Inspector    │
                         │   └─────────────────────────────────┘
                         │                 │
                         │                 ▼
                         │        ┌────────────────┐
                         │        │  USER ACTION   │
                         │        └────────────────┘
                         │           │         │
                         │    Continue      Disable
                         │    Button        Auto-Pause
                         │           │         │
                         │           ▼         ▼
                         │   ┌──────────┐  ┌──────────┐
                         │   │ RESUME   │  │ RESUME + │
                         │   │          │  │ DISABLE  │
                         │   └──────────┘  └──────────┘
                         │           │         │
                         │           └────┬────┘
                         │                │
                         └────────────────┤
                                          │
                                          ▼
                              ┌─────────────────┐
                              │  CONTINUE       │
                              │  PROCESSING     │
                              └─────────────────┘
                                          │
                                          ▼
                              ┌─────────────────┐
                              │  Next Frame     │
                              └─────────────────┘
                                          │
                                          └──────┐
                                                 │
                    ┌────────────────────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  End of Video │
            │  or Stop      │
            └───────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  PROCESSING COMPLETE  │
        │  - Release resources  │
        │  - Show Gallery       │
        └───────────────────────┘
```

## 🔄 State Transitions

```
┌──────────┐
│   IDLE   │  ← Initial state
└────┬─────┘
     │ [Start Counting]
     ▼
┌──────────┐
│PROCESSING│  ← Video playing, processing frames
└────┬─────┘
     │
     │ [Vehicle Detected + Auto-Pause ON]
     ▼
┌──────────┐
│  PAUSED  │  ← Waiting for user action
└────┬─────┘
     │
     │ [Continue Button] or [Disable Auto-Pause]
     ▼
┌──────────┐
│PROCESSING│  ← Resume from paused frame
└────┬─────┘
     │
     │ [End of Video] or [Stop Button]
     ▼
┌──────────┐
│ STOPPED  │  ← Processing complete
└──────────┘
```

## 📊 Data Flow

```
┌─────────────┐
│ Video Frame │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ YOLO Model  │ → detections[]
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Tracker   │ → tracks[] (with IDs)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Counter   │ → counting_events[]
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  IF counting_event_occurred:    │
│    1. Crop vehicle image        │
│    2. Save to storage           │
│    3. Update Inspector          │
│    4. Add to event_history      │
│    5. Check auto-pause          │
└─────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  IF should_pause:               │
│    pause_ctrl.pause(frame_num)  │
│    Break loop                   │
└─────────────────────────────────┘
```

## 🎨 UI State Changes

### State 1: Normal Processing
```
┌────────────────────────────────────────────────┐
│ 3. Process Media                               │
├────────────────────────────────────────────────┤
│ [▶️ Start]  [⏹️ Stop]                          │
│                                                 │
│ ☑️ Auto-pause when vehicle detected   ✓ ON    │
├─────────────────────────┬──────────────────────┤
│                         │ 👁️ Inspector         │
│  Live Feed              │ Objects Detected     │
│  [Frame 100]            │ (waiting...)         │
└─────────────────────────┴──────────────────────┘
```

### State 2: Vehicle Detected → Auto-Paused
```
┌────────────────────────────────────────────────┐
│ 3. Process Media                               │
├────────────────────────────────────────────────┤
│ [▶️ Start]  [⏹️ Stop]  [▶️ Continue]          │
│                                                 │
│ ☑️ Auto-pause when vehicle detected   ✓ ON    │
│                                                 │
│ ⏸️ PAUSED at frame 245 | Vehicle detected!    │
├─────────────────────────┬──────────────────────┤
│                         │ 👁️ Inspector         │
│  Live Feed              │ Objects Detected     │
│  [Frame 245]            │ ┌────────────────┐  │
│  (paused)               │ │ [Vehicle Img]  │  │
│                         │ │ CAR #123       │  │
│                         │ │ Conf: 0.95     │  │
│                         │ └────────────────┘  │
└─────────────────────────┴──────────────────────┘
```

### State 3: User Clicks Continue
```
┌────────────────────────────────────────────────┐
│ 3. Process Media                               │
├────────────────────────────────────────────────┤
│ [▶️ Start]  [⏹️ Stop]                          │
│                                                 │
│ ☑️ Auto-pause when vehicle detected   ✓ ON    │
├─────────────────────────┬──────────────────────┤
│                         │ 👁️ Inspector         │
│  Live Feed              │ Objects Detected     │
│  [Frame 246]            │ (waiting for next...) │
│  (resumed)              │                      │
└─────────────────────────┴──────────────────────┘
```

## ⚙️ Code Flow

```python
# 1. User enables auto-pause
auto_pause = st.checkbox("⏸️ Auto-pause when vehicle detected", value=True)
st.session_state.pause_controller.set_auto_pause(auto_pause)

# 2. Processing loop
while cap.isOpened():
    # Check if paused
    if pause_ctrl.is_paused:
        status_text.warning("⏸️ Video paused. Click Continue to resume.")
        if last_vis_frame is not None:
            st_frame.image(last_vis_frame, ...)  # Keep showing frame
        break  # Exit loop, wait for user action
    
    # Read and process frame
    ret, frame = cap.read()
    detections, tracks = detector.detect_with_tracking(frame, ...)
    updates = counter.update(tracks, prev_tracks)
    
    # Check for counting events
    counting_event_occurred = False
    if 'current_events' in updates and updates['current_events']:
        counting_event_occurred = True
        
        # Process each detected vehicle
        for event in updates['current_events']:
            # Crop and save vehicle image
            crop_img = ImageProcessor.crop_vehicle(frame, event['bbox'])
            vehicle_storage.save_image(crop_img, metadata)
            
            # Update Inspector
            st.session_state.event_history.insert(0, {
                'img': crop_img,
                'id': event['track_id'],
                'class': event['class_name'],
                ...
            })
    
    # Auto-pause if enabled and vehicle detected
    if pause_ctrl.should_pause(counting_event_occurred):
        pause_ctrl.pause(frame_count)
        logger.info(f"⏸️ Auto-paused at frame {frame_count}")
        # Continue to display current frame before pausing
    
    # Visualize and display
    vis_frame = visualizer.visualize_frame(frame, detections, tracks, ...)
    last_vis_frame = vis_frame  # Store for pause
    st_frame.image(vis_frame, ...)

# 3. User clicks Continue
if continue_btn:
    st.session_state.pause_controller.resume()
    st.rerun()  # Restart script, resume from paused frame
```

## 🔍 Inspector Panel Update

```
┌──────────────────────────────────────┐
│ 👁️ Inspector                         │
│ Objects Detected                     │
├──────────────────────────────────────┤
│                                      │
│  ┌────────────────────────────────┐ │
│  │                                │ │
│  │     [Vehicle Image]            │ │
│  │                                │ │
│  └────────────────────────────────┘ │
│                                      │
│  CAR #123 - Middle Line             │
│  Confidence: 0.95                    │
│                                      │
└──────────────────────────────────────┘
        │
        │ Updates when vehicle detected
        ▼
┌──────────────────────────────────────┐
│ 📋 Recently Detected Vehicles        │
├──────────────────────────────────────┤
│ [Img1]  [Img2]  [Img3]  [Img4]      │
│ CAR#123 CAR#124 MOTO#45 CAR#125     │
│                                      │
│ [Img5]  [Img6]  [Img7]  [Img8]      │
│ TRUCK#7 CAR#126 CAR#127 MOTO#46     │
└──────────────────────────────────────┘
```

## 📈 Performance Timeline

```
Time →

Frame 1-244: Normal Processing
├─ Detect → Track → Count → Display
├─ ~30 FPS
└─ No pause

Frame 245: Vehicle Detected!
├─ Detect → Track → Count → PAUSE
├─ Crop vehicle image
├─ Update Inspector
├─ Store last_vis_frame
└─ Break loop

Paused State: Waiting for User
├─ Display last_vis_frame
├─ Show pause message
├─ Show Continue button
└─ Inspector shows vehicle

User Clicks Continue:
├─ Resume from frame 245
├─ Streamlit rerun (~1-2s)
└─ Continue processing

Frame 246-end: Normal Processing
└─ Continue until next detection or end
```

---

**Visual Guide Version**: 1.0  
**Last Updated**: December 17, 2025  
**Related Docs**: [AUTO_PAUSE_FEATURE.md](AUTO_PAUSE_FEATURE.md)
