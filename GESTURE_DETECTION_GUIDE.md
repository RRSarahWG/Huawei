# Gesture Detection Guide & Threshold Tuning

## How Each Gesture is Detected

### 1. CURSOR MOVEMENT (Index Finger)

**File:** `src/utils.py` and `src/gesture_engine.py`

**Detection Logic:**
```python
# In utils.py: get_finger_extended()
A finger is "extended" if:
  - Tip Y-coordinate < PIP Y-coordinate - margin
  - margin = 0.02 (tunable)

# In gesture_engine.py:
if index_extended:
    current_gesture = GestureState.MOVE
```

**Coordinate Mapping:**
```python
# In utils.py: normalize_to_screen()
norm_x/y (0-1) → screen_x/y (pixels)

If mirror=True:
  screen_x = (1 - norm_x) * screen_width
  screen_y = norm_y * screen_height
```

**Smoothing (Jitter Reduction):**
```python
# In main.py: smooth_coordinate() with alpha=0.3
smooth_x = alpha * current_x + (1-alpha) * previous_x

Higher alpha (0.5-0.7) = less smoothing, more responsive
Lower alpha (0.1-0.2) = more smoothing, less responsive
```

**Where to Adjust:**
- **Finger not recognized:** Decrease margin in `get_finger_extended()` (line 28 of utils.py)
- **Too sensitive:** Increase margin to 0.03-0.05
- **Jittery cursor:** Increase smoothing alpha in main.py (line ~38)

---

### 2. PINCH (Click & Drag)

**File:** `src/gesture_engine.py` and `src/mouse_controller.py`

**Detection Logic:**
```python
# In gesture_engine.py:
distance(thumb_tip, index_tip) < threshold

with hysteresis:
  - Enter pinch: distance < 0.05
  - Exit pinch: distance > 0.07
  (Prevents flicker when transitioning)
```

**State Transition:**
```
Pinch Start (< 0.05 distance):
  → PINCH_CLICK state

Hold for > 0.05 seconds:
  → PINCH_DRAG state
    ├─ mouseDown()
    ├─ continuous moveTo()
    └─ mouseUp() on release

Quick release:
  → Single left-click (0.4s cooldown)
```

**Where to Adjust:**
- **Threshold too tight:** Increase `pinch_hysteresis_enter` to 0.06-0.08 (gesture_engine.py line 47)
- **Too sensitive:** Decrease to 0.03-0.04
- **Drag not working:** Check `pinch_min_duration` is 0.05s (gesture_engine.py line 50)
- **Click spamming:** Increase `click_cooldown` in mouse_controller.py (line 21)

---

### 3. RIGHT-CLICK (Two Fingers)

**File:** `src/gesture_engine.py` and `src/utils.py`

**Detection Logic:**
```python
# In gesture_engine.py: _update_gesture_state()
if (index_extended and 
    middle_extended and 
    not ring_extended and 
    not pinky_extended):
    current_gesture = GestureState.RIGHT_CLICK
```

**Finger Extension Criteria:**
```
Each finger checked with:
  tip.y < pip.y - margin (margin=0.02)

For reliable detection:
  - Keep hand upright
  - Extend fingers clearly
  - Keep other fingers folded
```

**Cooldown:**
```python
# In main.py
right_click_cooldown = 0.8  # seconds between triggers
```

**Where to Adjust:**
- **Gesture not detected:** 
  - Decrease margin in `get_finger_extended()` to 0.01
  - Increase MediaPipe confidence: `min_detection_confidence=0.8`
- **Too sensitive:** Increase margin to 0.03
- **Spamming right-clicks:** Increase cooldown to 1.0-1.5s

---

### 4. SCROLL (Thumbs or Hand Motion)

**File:** `src/utils.py` and `src/gesture_engine.py`

**Primary Detection (Thumbs Up/Down):**

```python
# In utils.py: is_thumb_up()
Thumbs Up condition:
  1. thumb_tip.y < thumb_ip.y - 0.05
     (Thumb tip above IP joint)
  2. thumb_ip.y < wrist.y - 0.1
     (Thumb IP above wrist, extended)

# In utils.py: is_thumb_down()
Thumbs Down condition:
  1. thumb_tip.y > thumb_ip.y + 0.05
     (Thumb tip below IP joint)
  2. wrist.y < thumb_ip.y - 0.1
     (Wrist above IP, thumb extended down)
```

**Fallback Detection (Hand Motion):**
```python
# In utils.py: get_hand_vertical_velocity()
if index+middle extended:
  velocity = current_hand_y - previous_hand_y
  
  if velocity > threshold:  # Hand moving down
    → Scroll down
  elif velocity < -threshold:  # Hand moving up
    → Scroll up
```

**Cooldown:**
```python
# In main.py
scroll_cooldown = 0.15  # seconds between scroll events
```

**Where to Adjust:**
- **Thumbs not detected:** 
  - Adjust thresholds in `is_thumb_up()`/`is_thumb_down()` (lines 120-145)
  - Change 0.05, 0.1 values to 0.03-0.07
- **Hand motion scroll not working:**
  - Decrease `scroll_velocity_threshold` in gesture_engine.py (line 59)
- **Scroll spamming:** Increase cooldown to 0.25-0.5s

---

### 5. SCREENSHOT (Palm → Fist Transition)

**File:** `src/utils.py` and `src/gesture_engine.py`

**Detection Logic:**

```python
# In utils.py: is_open_palm()
Open Palm when ALL extended:
  - index.y < index_pip.y - 0.02
  - middle.y < middle_pip.y - 0.02
  - ring.y < ring_pip.y - 0.02
  - pinky.y < pinky_pip.y - 0.02

# In utils.py: is_fist()
Fist when ALL folded:
  - No fingers above threshold
```

**State Machine:**
```python
# In gesture_engine.py: _update_gesture_state()
if (was_palm_open and is_fist_now):
    current_gesture = GestureState.SCREENSHOT
    → pyautogui.screenshot()
    → Save to screenshots/screenshot_YYYY-MM-DD_HH-MM-SS.png
```

**Cooldown:**
```python
# In mouse_controller.py
screenshot_cooldown = 2.0  # seconds
```

**Where to Adjust:**
- **Screenshot not triggered:**
  - Check open palm detection - increase margins to 0.03
  - Verify all 4 fingers clearly extended and folded
- **False positives:** 
  - Increase margin to 0.03 to require clearer detection
  - Increase cooldown to 3.0-5.0s

---

## Complete Threshold Reference

### File: `src/gesture_engine.py`

| Threshold | Line | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `min_detection_confidence` | 39 | 0.7 | 0.5-0.9 | Hand detection quality |
| `min_tracking_confidence` | 40 | 0.5 | 0.3-0.9 | Hand tracking smoothness |
| `pinch_hysteresis_enter` | 47 | 0.05 | 0.03-0.08 | Distance to start pinch |
| `pinch_hysteresis_exit` | 48 | 0.07 | 0.05-0.10 | Distance to end pinch |
| `pinch_min_duration` | 50 | 0.05s | 0.01-0.2s | Minimum time for drag |
| `scroll_velocity_threshold` | 59 | 0.05 | 0.02-0.10 | Hand motion for scroll |

### File: `src/utils.py`

| Function | Line | Default | Purpose |
|----------|------|---------|---------|
| `get_finger_extended()` | 28 | margin=0.02 | Finger extension detection |
| `smooth_coordinate()` | 42 | alpha=0.3 | Cursor smoothing (0.1-0.7) |
| `is_thumb_up()` | 120 | 0.05, 0.1 | Thumb up thresholds |
| `is_thumb_down()` | 145 | 0.05, 0.1 | Thumb down thresholds |

### File: `src/mouse_controller.py`

| Cooldown | Line | Default | Purpose |
|----------|------|---------|---------|
| `click_cooldown` | 21 | 0.4s | Pinch tap debounce |
| `right_click_cooldown` | 22 | 0.8s | Right-click debounce |
| `scroll_cooldown` | 23 | 0.05s | Scroll event rate limit |
| `screenshot_cooldown` | 24 | 2.0s | Screenshot debounce |

### File: `main.py`

| Setting | Line | Default | Purpose |
|---------|------|---------|---------|
| cursor_smoothing_alpha | ~38 | 0.3 | EMA smoothing for cursor (0.1-0.7) |
| right_click_trigger_cooldown | 73 | 0.8s | Additional right-click cooldown |
| scroll_trigger_cooldown | 76 | 0.15s | Additional scroll cooldown |

---

## Tuning Workflow

### Step 1: Test Detection Confidence
```python
# In gesture_engine.py, increase detection confidence
self.hands = self.mp_hands.Hands(
    min_detection_confidence=0.8,  # Increase from 0.7
    min_tracking_confidence=0.6     # Increase from 0.5
)
```

### Step 2: Adjust Finger Extension
```python
# In utils.py: get_finger_extended()
margin = 0.03  # Increase if fingers not detected (too strict)
              # Decrease if too sensitive
```

### Step 3: Fine-tune Pinch
```python
# In gesture_engine.py:
self.pinch_hysteresis_enter = 0.06  # Make it easier to enter pinch
self.pinch_hysteresis_exit = 0.08
```

### Step 4: Reduce Jitter
```python
# In main.py:
self.smoothed_x = smooth_coordinate(x_pixel, self.smoothed_x, alpha=0.5)
```

### Step 5: Adjust Cooldowns
```python
# In mouse_controller.py or main.py:
self.click_cooldown = 0.3  # More responsive (spam risk)
self.right_click_cooldown = 0.6  # Less delay
```

---

## Testing Each Gesture

### Test Cursor Movement:
1. Extend index finger only
2. Move finger around
3. Check cursor follows smoothly
4. **Adjust:** smoothing alpha if jittery

### Test Pinch Click:
1. Bring thumb and index tips together quickly
2. Release quickly
3. Should single-click
4. **Adjust:** `pinch_hysteresis_enter` if not detecting

### Test Pinch Drag:
1. Bring thumb and index together
2. Hold for 0.2 seconds
3. Drag while pinching
4. Release to stop drag
5. **Adjust:** `pinch_min_duration` if drag not working

### Test Right-Click:
1. Extend index and middle only
2. Keep ring and pinky folded
3. Should trigger right-click
4. **Adjust:** finger extension margin if not detecting

### Test Scroll:
1. Show thumbs up - should scroll up
2. Show thumbs down - should scroll down
3. **Fallback:** Extend index+middle, move hand up/down
4. **Adjust:** thumb thresholds in `is_thumb_up/down()`

### Test Screenshot:
1. Open palm (all fingers spread)
2. Make fist (close all fingers)
3. Should save screenshot to screenshots/
4. **Adjust:** finger extension margin if transition not detected

---

## Performance Optimization

**If FPS is low (<20):**

1. Reduce camera resolution:
```python
# In main.py: __init__()
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  # Reduce from 1280
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Reduce from 720
```

2. Reduce detection confidence (faster but less accurate):
```python
# In gesture_engine.py
min_detection_confidence=0.6  # Reduce from 0.7
```

3. Disable landmark drawing:
```python
# In main.py: _draw_overlay()
# Comment out: self._draw_landmarks(display_frame, landmarks)
```

---

## Common Tuning Scenarios

### Scenario: Pinch doesn't register

**Solution 1:** Make threshold wider
```python
pinch_hysteresis_enter = 0.07  # Increase
pinch_hysteresis_exit = 0.09
```

**Solution 2:** Increase detection confidence
```python
min_detection_confidence = 0.8
```

### Scenario: Cursor too jittery

**Solution:** Increase smoothing
```python
alpha = 0.5  # Increase from 0.3
```

### Scenario: Right-click triggers accidentally

**Solution:** Increase finger extension requirement
```python
# In utils.py: get_finger_extended()
margin = 0.03  # Increase from 0.02
```

### Scenario: Scrolling is choppy

**Solution:** Reduce scroll cooldown
```python
scroll_trigger_cooldown = 0.1  # Decrease from 0.15
```

---

## Debugging Tips

1. **Enable print statements** in `gesture_engine.py`:
```python
print(f"Current gesture: {self.current_gesture.value}")
print(f"Pinch distance: {distance}")
```

2. **Check landmark positions** using the overlay (Press H for help)

3. **Monitor FPS** in the window title - should be 20+

4. **Test in good lighting** - improves detection significantly

5. **Use validate_setup.py** to verify dependencies

---

End of Gesture Detection Guide
