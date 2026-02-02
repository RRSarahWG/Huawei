"""
Configuration file for gesture control system.
Customize these values to tune gesture detection for your environment.
"""

# ============================================================================
# CAMERA SETTINGS
# ============================================================================

CAMERA_ID = 0                          # Webcam index (0 = default)
CAMERA_WIDTH = 1280                    # Camera resolution width
CAMERA_HEIGHT = 720                    # Camera resolution height

# ============================================================================
# MEDIAPIPE HAND DETECTION
# ============================================================================

# Hand detection confidence (0.0-1.0)
# Higher = more accurate but slower, lower = faster but less reliable
MIN_DETECTION_CONFIDENCE = 0.5

# Hand tracking confidence (0.0-1.0)
# How confident MediaPipe should be about tracking a detected hand
MIN_TRACKING_CONFIDENCE = 0.5

# ============================================================================
# FINGER EXTENSION DETECTION
# ============================================================================

# Y-distance margin between finger tip and PIP joint for "extended" state
# Lower value = stricter requirement (only clearly extended fingers)
# Higher value = more lenient (slightly bent fingers count)
FINGER_EXTENSION_MARGIN = 0.03  # Range: 0.01-0.05

# ============================================================================
# PINCH DETECTION (Thumb + Index)
# ============================================================================

# Distance threshold for pinch (normalized coordinates, 0-1)
PINCH_ENTER_THRESHOLD = 0.07    # Start pinch when tips closer than this
PINCH_EXIT_THRESHOLD = 0.09     # End pinch when tips further than this
# Hysteresis prevents flickering between pinch/no-pinch

# Minimum pinch duration before entering DRAG mode (seconds)
PINCH_DRAG_MIN_DURATION = 0.08

# ============================================================================
# COOLDOWN TIMERS (seconds)
# ============================================================================

# Single left-click cooldown (prevents spam from quick pinch taps)
CLICK_COOLDOWN = 0.3

# Right-click cooldown (prevents repeated right-clicks)
RIGHT_CLICK_COOLDOWN = 0.8

# Scroll event cooldown (small, prevents lag/spam)
SCROLL_COOLDOWN = 0.08

# Screenshot capture cooldown (prevents rapid screenshots)
SCREENSHOT_COOLDOWN = 2.0

# ============================================================================
# CURSOR SMOOTHING
# ============================================================================

# Exponential Moving Average (EMA) smoothing factor (0.0-1.0)
# Higher value (0.5-0.7) = more responsive but jittery
# Lower value (0.1-0.3) = smoother but less responsive
CURSOR_SMOOTHING_ALPHA = 0.5

# ============================================================================
# SCROLL DETECTION
# ============================================================================

# Velocity threshold for hand motion-based scrolling (fallback)
# Used when thumbs up/down detection is unstable
HAND_VELOCITY_THRESHOLD = 0.05

# Amount to scroll per event
SCROLL_AMOUNT = 3

# ============================================================================
# THUMB GESTURES
# ============================================================================

# Thresholds for thumbs up/down detection
THUMB_EXTENSION_THRESHOLD = 0.05      # Tip distance from IP joint
THUMB_ELEVATION_THRESHOLD = 0.1       # IP/Wrist relative height

# ============================================================================
# PALM AND FIST DETECTION
# ============================================================================

# Margin for determining if fingers are extended (for palm detection)
PALM_FINGER_MARGIN = 0.02

# ============================================================================
# DISPLAY SETTINGS
# ============================================================================

# Show FPS counter in overlay
SHOW_FPS = True

# Show gesture name in overlay
SHOW_GESTURE_LABEL = True

# Show hand landmarks and skeleton
SHOW_LANDMARKS = True

# Show help text by default (toggle with 'H' key)
SHOW_HELP_ON_START = True

# ============================================================================
# PYAUTOGUI SAFETY
# ============================================================================

# Enable failsafe: moving mouse to (0,0) stops all mouse actions
# IMPORTANT: Keep this True for safety
PYAUTOGUI_FAILSAFE = True

# ============================================================================
# SCREENSHOT STORAGE
# ============================================================================

# Directory to save screenshots
SCREENSHOT_DIR = "screenshots"

# Screenshot filename format (Python datetime format)
SCREENSHOT_FORMAT = "screenshot_%Y-%m-%d_%H-%M-%S.png"

# TEMPORARY: Disable screenshot if Pillow/pyscreeze issues
ENABLE_SCREENSHOTS = True

# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

# Maximum number of hands to detect (keep at 1 for single-hand control)
MAX_HANDS = 1

# Coordinate mirroring (for selfie-view camera)
# True = flip X coordinate (normal for front camera)
# False = don't flip (for rear camera or special setups)
MIRROR_COORDINATES = True

# Print debug information to console
DEBUG_MODE = False

# ============================================================================
# HOTKEY BINDINGS
# ============================================================================

# Keys are ASCII codes or cv2.waitKey() codes
HOTKEY_QUIT = ord('q')                 # Q to quit
HOTKEY_PAUSE = ord('p')                # P to pause/resume
HOTKEY_HELP = ord('h')                 # H to toggle help
HOTKEY_EMERGENCY_STOP = 27              # ESC to emergency stop

# ============================================================================
# TUNING PROFILES (For different environments)
# ============================================================================

# Choose which profile to use: 'default', 'sensitive', 'relaxed', 'strict'
PROFILE = 'default'

PROFILES = {
    'default': {
        'min_detection_confidence': 0.7,
        'pinch_enter': 0.05,
        'pinch_exit': 0.07,
        'click_cooldown': 0.4,
        'finger_margin': 0.02,
    },
    'sensitive': {
        # Lower thresholds for easier gesture triggering
        'min_detection_confidence': 0.6,
        'pinch_enter': 0.06,
        'pinch_exit': 0.09,
        'click_cooldown': 0.3,
        'finger_margin': 0.01,
    },
    'relaxed': {
        # Higher thresholds for fewer false positives
        'min_detection_confidence': 0.8,
        'pinch_enter': 0.04,
        'pinch_exit': 0.06,
        'click_cooldown': 0.5,
        'finger_margin': 0.03,
    },
    'strict': {
        # Very strict detection, fewest false positives
        'min_detection_confidence': 0.9,
        'pinch_enter': 0.03,
        'pinch_exit': 0.05,
        'click_cooldown': 0.6,
        'finger_margin': 0.04,
    },
}

# ============================================================================
# FUNCTION TO APPLY PROFILE
# ============================================================================

def get_config():
    """
    Get configuration dictionary based on selected profile.
    Returns merged config with profile overrides applied.
    """
    config = {
        'camera_id': CAMERA_ID,
        'camera_width': CAMERA_WIDTH,
        'camera_height': CAMERA_HEIGHT,
        'min_detection_confidence': MIN_DETECTION_CONFIDENCE,
        'min_tracking_confidence': MIN_TRACKING_CONFIDENCE,
        'finger_extension_margin': FINGER_EXTENSION_MARGIN,
        'pinch_enter_threshold': PINCH_ENTER_THRESHOLD,
        'pinch_exit_threshold': PINCH_EXIT_THRESHOLD,
        'click_cooldown': CLICK_COOLDOWN,
        'right_click_cooldown': RIGHT_CLICK_COOLDOWN,
        'scroll_cooldown': SCROLL_COOLDOWN,
        'screenshot_cooldown': SCREENSHOT_COOLDOWN,
        'cursor_smoothing_alpha': CURSOR_SMOOTHING_ALPHA,
        'show_fps': SHOW_FPS,
        'show_gesture_label': SHOW_GESTURE_LABEL,
        'show_landmarks': SHOW_LANDMARKS,
        'pyautogui_failsafe': PYAUTOGUI_FAILSAFE,
    }
    
    # Apply profile overrides if not using 'default'
    if PROFILE in PROFILES and PROFILE != 'default':
        profile = PROFILES[PROFILE]
        config.update(profile)
    
    return config


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    config = get_config()
    print("Current Configuration:")
    print("-" * 50)
    for key, value in config.items():
        print(f"{key:.<40} {value}")
    print("-" * 50)
