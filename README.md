# Gesture-Based Desktop Control System

A Python application that allows you to control your desktop using hand gestures detected via webcam. Uses MediaPipe for hand tracking and OpenCV for camera input.

## Features

✋ **Gesture Support:**
- **Index Finger** → Smooth cursor movement
- **Pinch (Thumb + Index)** → Click and drag operations
- **Two Fingers (Index + Middle)** → Right-click with cooldown
- **Thumbs Up/Down** → Scroll up/down (with fallback to hand motion)
- **Open Palm → Fist** → Take screenshot (with cooldown)

🎯 **Quality Features:**
- Cursor smoothing (EMA filter) to reduce jitter
- Gesture debouncing with configurable cooldowns
- Visual FPS counter and gesture label display
- Hand landmark visualization
- Help overlay with gesture guide
- PyAutoGUI failsafe (mouse to corner stops actions)

⌨️ **Hotkeys:**
- **Q** - Quit application
- **P** - Pause/Resume mouse control (camera still active)
- **H** - Toggle help text overlay
- **ESC** - Emergency stop (pause control immediately)

## Requirements

- **Python 3.8+**
- **Webcam** with reasonable lighting
- **Windows/Mac/Linux** (tested on Windows)

## Installation

### 1. Clone or Download Project

```bash
cd path/to/Huawei
```

### 2. Create Virtual Environment (Recommended)

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
```

The application will:
1. Request camera access (grant permission if prompted)
2. Open a camera window with gesture detection
3. Display FPS, current gesture, and hand landmarks
4. Control your mouse based on detected gestures

## Project Structure

```
Huawei/
├── main.py                    # Entry point - runs the main application
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── src/
│   ├── gesture_engine.py      # MediaPipe gesture detection + state machine
│   ├── mouse_controller.py    # PyAutoGUI wrapper with cooldown management
│   └── utils.py               # Helper functions (distance, smoothing, etc.)
└── screenshots/               # Auto-created folder for screenshot storage
    └── screenshot_*.png       # Screenshots saved with timestamp
```

## Gesture Detection Details

### Cursor Movement (Index Finger)

- **Detection:** Index finger tip is extended and above PIP joint
- **Mapping:** Normalized camera coordinates (0-1) are mapped to screen pixels
- **Smoothing:** EMA filter with α=0.3 reduces jitter
- **Location:** `src/utils.py` - `get_finger_extended()`, `normalize_to_screen()`

### Pinch (Click & Drag)

- **Detection:** Distance between thumb tip and index tip < 0.05 (normalized)
- **Hysteresis:** Enter at 0.05, exit at 0.07 (prevents flicker)
- **Click Tap:** Quick pinch release triggers a left-click (0.4s cooldown)
- **Drag:** Pinch held for >0.05s enters drag mode
  - Pinch start → `mouseDown()`
  - Pinch hold → `moveTo()` while down
  - Pinch release → `mouseUp()`
- **Location:** `src/gesture_engine.py` - `_update_gesture_state()`, `src/mouse_controller.py`

### Right-Click (Two Fingers)

- **Detection:** Index + Middle extended, Ring + Pinky folded
- **Trigger:** Detected state for >0.8s before triggering (cooldown prevents spam)
- **Threshold Adjustment:** Modify `get_finger_extended()` margin in `src/utils.py` (line 28)
- **Location:** `src/gesture_engine.py` - `_update_gesture_state()`

### Scroll (Thumbs or Hand Motion)

**Primary (Thumbs Up/Down):**
- **Thumbs Up:** Thumb tip above thumb IP, wrist below thumb
- **Thumbs Down:** Thumb tip below thumb IP, wrist above thumb
- **Location:** `src/utils.py` - `is_thumb_up()`, `is_thumb_down()`

**Fallback (Two Fingers + Hand Motion):**
- Index + Middle extended + vertical hand movement
- Detects hand center vertical velocity
- Location: `src/utils.py` - `get_hand_vertical_velocity()`

**Cooldown:** 0.15s between scroll events to prevent spam

### Screenshot (Palm → Fist Transition)

- **Open Palm:** All 4 fingers (index, middle, ring, pinky) extended
- **Fist:** All 4 fingers folded, any thumb position okay
- **Trigger:** Transition from open → fist (not holding fist)
- **Storage:** `screenshots/screenshot_YYYY-MM-DD_HH-MM-SS.png`
- **Cooldown:** 2s between screenshots
- **Location:** `src/utils.py` - `is_open_palm()`, `is_fist()`

## Cooldown Configuration

All cooldowns are defined in `src/mouse_controller.py` in the `MouseController.__init__()` method:

```python
self.click_cooldown = 0.4              # Pinch tap
self.right_click_cooldown = 0.8        # Right-click gesture
self.scroll_cooldown = 0.05            # Individual scroll events
self.screenshot_cooldown = 2.0         # Screenshot transition
```

Adjust these values to control gesture sensitivity.

## Threshold Tuning

### Pinch Detection

Located in `src/gesture_engine.py`:
```python
self.pinch_hysteresis_enter = 0.05     # Distance to start pinch
self.pinch_hysteresis_exit = 0.07      # Distance to end pinch
```

**Adjust if:**
- Pinch isn't detected: increase threshold (0.06, 0.07, 0.08)
- Too sensitive: decrease threshold (0.03, 0.04)

### Finger Extension

Located in `src/utils.py` - `get_finger_extended()`:
```python
margin = 0.02  # Y-distance between tip and PIP for extension
```

**Adjust if:**
- Fingers not recognized as extended: decrease margin (0.01)
- Too sensitive: increase margin (0.03)

### Scroll Velocity (Fallback)

Located in `src/gesture_engine.py`:
```python
self.scroll_velocity_threshold = 0.05
```

**Adjust if:**
- Hand motion not triggering scroll: decrease threshold
- Too sensitive: increase threshold

## Troubleshooting

### Camera Not Found

**Error:** `RuntimeError: Cannot open camera. Check permissions.`

**Solutions:**
1. Ensure webcam is plugged in and not used by other applications
2. **Windows:** Check Settings → Privacy & Security → Camera → Allowed apps
3. Grant VS Code or Python permission to access camera
4. Try restarting the application

### Gestures Not Detected

**Problem:** Gestures don't trigger or trigger incorrectly

**Debugging:**
1. Check lighting - MediaPipe works best with good illumination
2. Enable help overlay (Press **H**) to see detection thresholds
3. Ensure hand is fully visible in camera frame
4. Increase detection confidence:
   - `src/gesture_engine.py` → `GestureEngine.__init__()`
   - Increase `min_detection_confidence` (default 0.7, try 0.8-0.9)

**Specific Gesture Issues:**

| Issue | Solution |
|-------|----------|
| Pinch too sensitive | Increase `pinch_hysteresis_enter` to 0.06-0.07 |
| Pinch doesn't trigger | Decrease to 0.03-0.04 |
| Fingers not recognized | Adjust `margin` in `get_finger_extended()` |
| Thumbs up/down unstable | Enable verbose logging to check detection |
| Right-click spams | Increase `right_click_cooldown` in `MouseController` |

### Mouse Movement Jittery

**Solution:** Increase smoothing factor in `main.py`:
```python
self.smoothed_x = smooth_coordinate(x_pixel, self.smoothed_x, alpha=0.5)  # Increase from 0.3
```
Higher alpha = more responsive but jitterier. Lower alpha = smoother but less responsive.

### PyAutoGUI Failsafe Triggered

**Error:** Mouse actions stop working

**Explanation:** You moved the mouse to screen corner (0,0) - failsafe activated

**Solution:**
1. Move mouse away from corner to resume
2. Disable failsafe in `main.py` (line 28): `MouseController(enable_failsafe=False)`
   - ⚠️ Only disable if you're careful - failsafe is a safety feature!

## Usage Tips

1. **Lighting:** Good lighting helps gesture detection. Avoid backlighting.

2. **Distance:** Sit 60-80 cm from camera for best results.

3. **One Hand:** The system uses only one hand. Keep other hand out of frame.

4. **Finger Extension:** Fingers must be clearly extended for detection. Slight bends may not register.

5. **Pinch Sensitivity:** Adjust `pinch_hysteresis_enter` for better pinch reliability.

6. **Pause for Adjustments:** Press **P** to pause control while you adjust setup.

## Performance

- **Target FPS:** 30+ (depends on camera and hardware)
- **Latency:** ~100-150ms (camera to action)
- **CPU Usage:** ~10-20% on modern hardware

Display FPS in overlay helps diagnose performance issues.

## Advanced Configuration

### MediaPipe Confidence Thresholds

In `src/gesture_engine.py`:
```python
self.hands = self.mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,      # Increase to 0.8-0.9 for reliability
    min_tracking_confidence=0.5         # Increase for better tracking
)
```

### Screen Coordinate Mapping

In `src/utils.py` - `normalize_to_screen()`:
- Set `mirror=True` for mirrored camera (default)
- Set `mirror=False` for non-mirrored mapping

## Supported Platforms

- ✅ Windows (tested)
- ✅ macOS
- ✅ Linux (may require additional camera permissions)

## Known Limitations

1. **One hand only** - Multi-hand support requires code changes
2. **Hand orientation** - Works best with upright hand
3. **Thumbs detection** - Can be unstable; fallback uses hand motion
4. **Occlusion** - Hand must be fully visible to camera
5. **Complex gestures** - Current system uses simple gesture detection

## Future Enhancements

- [ ] Multi-hand support for two-handed gestures
- [ ] Gesture recording/macro system
- [ ] More gesture types (peace sign, OK sign, etc.)
- [ ] Configuration UI
- [ ] Hand pose estimation for complex gestures
- [ ] Gesture history/undo
- [ ] Customizable gesture-to-action mapping

## License

This project is provided as-is for educational and personal use.

## Support

For issues or improvements:
1. Check the Troubleshooting section above
2. Enable debug output by adding `print()` statements in `src/gesture_engine.py`
3. Verify all dependencies installed: `pip list`

## Credits

- **MediaPipe:** Hand detection and landmark tracking
- **OpenCV:** Camera and image processing
- **PyAutoGUI:** Cross-platform mouse control
