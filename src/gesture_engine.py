"""
Gesture detection engine using MediaPipe Hands.
Implements state machine for gesture detection with debouncing.
"""

import cv2
import mediapipe as mp
import time
from enum import Enum
from typing import Optional, Tuple
from src.utils import (
    distance, get_finger_extended, is_pinch, get_hand_center,
    is_thumb_up, is_thumb_down, get_hand_vertical_velocity,
    is_open_palm, is_fist
)


class GestureState(Enum):
    """Enumeration of possible gesture states."""
    IDLE = "IDLE"
    MOVE = "MOVE"
    PINCH_CLICK = "PINCH-CLICK"
    PINCH_DRAG = "PINCH-DRAG"
    RIGHT_CLICK = "RIGHT-CLICK"
    SCROLL_UP = "SCROLL-UP"
    SCROLL_DOWN = "SCROLL-DOWN"
    SCREENSHOT = "SCREENSHOT"


class GestureEngine:
    """Main gesture detection engine using MediaPipe."""
    
    def __init__(self):
        """Initialize gesture engine and MediaPipe."""
        # MediaPipe setup
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Current state
        self.current_gesture = GestureState.IDLE
        self.previous_gesture = GestureState.IDLE
        
        # Pinch detection
        self.pinch_threshold = 0.05  # Normalized coords
        self.pinch_hysteresis_enter = 0.05
        self.pinch_hysteresis_exit = 0.07
        self.is_currently_pinching = False
        self.pinch_start_time = None
        self.pinch_min_duration = 0.05  # Minimum duration to consider it a drag
        
        # Scrolling state
        self.last_hand_center = None
        self.scroll_velocity_threshold = 0.05
        
        # Screenshot transition detection
        self.was_palm_open = False
        self.current_hand_shape = None
        
        # Debouncing
        self.last_gesture_time = 0
        self.gesture_debounce_duration = 0.1
        
        # Smoothing (for cursor)
        self.smoothed_cursor_x = None
        self.smoothed_cursor_y = None
        self.cursor_smoothing_alpha = 0.3
    
    def process_frame(self, frame) -> Tuple[GestureState, Optional[dict]]:
        """
        Process a single camera frame and detect gestures.
        
        Args:
            frame: OpenCV frame (BGR format)
        
        Returns:
            Tuple of (GestureState, gesture_data_dict)
            gesture_data_dict contains specific info like cursor position, etc.
        """
        # Flip frame for selfie view and convert to RGB
        frame_rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        
        gesture_data = {}
        
        # If no hand detected
        if not results.multi_hand_landmarks:
            self.current_gesture = GestureState.IDLE
            self.last_hand_center = None
            return GestureState.IDLE, gesture_data
        
        # Get first hand
        hand_landmarks = results.multi_hand_landmarks[0]
        handedness = results.multi_handedness[0]
        is_right_hand = handedness.classification[0].label == "Right"
        
        # Extract key landmarks
        landmarks_list = [lm for lm in hand_landmarks.landmark]
        
        # Update gesture state
        self._update_gesture_state(landmarks_list, is_right_hand)
        
        # Prepare gesture data
        gesture_data = self._prepare_gesture_data(landmarks_list, is_right_hand)
        
        return self.current_gesture, gesture_data
    
    def _update_gesture_state(self, landmarks_list, is_right_hand: bool) -> None:
        """
        Update the current gesture state based on landmark analysis.
        
        Args:
            landmarks_list: List of 21 MediaPipe landmarks
            is_right_hand: True if right hand, False if left
        """
        # Analyze hand configuration
        index_tip = landmarks_list[8]
        index_pip = landmarks_list[6]
        middle_tip = landmarks_list[12]
        middle_pip = landmarks_list[10]
        ring_tip = landmarks_list[16]
        ring_pip = landmarks_list[14]
        pinky_tip = landmarks_list[20]
        pinky_pip = landmarks_list[18]
        thumb_tip = landmarks_list[4]
        wrist = landmarks_list[0]
        
        # Finger extension states
        index_extended = get_finger_extended(index_tip, index_pip, landmarks_list[7], is_right_hand)
        middle_extended = get_finger_extended(middle_tip, middle_pip, landmarks_list[11], is_right_hand)
        ring_extended = get_finger_extended(ring_tip, ring_pip, landmarks_list[15], is_right_hand)
        pinky_extended = get_finger_extended(pinky_tip, pinky_pip, landmarks_list[19], is_right_hand)
        
        # Check for specific gestures
        
        # 1. Pinch detection (thumb + index close)
        pinching = is_pinch(thumb_tip, index_tip, self.pinch_hysteresis_enter if not self.is_currently_pinching else self.pinch_hysteresis_exit)
        
        if pinching and not self.is_currently_pinching:
            self.is_currently_pinching = True
            self.pinch_start_time = time.time()
            self.current_gesture = GestureState.PINCH_CLICK
        elif not pinching and self.is_currently_pinching:
            self.is_currently_pinching = False
            self.current_gesture = GestureState.IDLE
        elif self.is_currently_pinching:
            # Check if it's a drag (held for a bit)
            hold_duration = time.time() - self.pinch_start_time
            if hold_duration > self.pinch_min_duration:
                self.current_gesture = GestureState.PINCH_DRAG
            else:
                self.current_gesture = GestureState.PINCH_CLICK
        
        # 2. Right click (index + middle extended, ring/pinky folded)
        elif index_extended and middle_extended and not ring_extended and not pinky_extended:
            self.current_gesture = GestureState.RIGHT_CLICK
        
        # 3. Scroll (check thumbs up/down first, fallback to hand motion)
        elif is_thumb_up(landmarks_list, is_right_hand):
            self.current_gesture = GestureState.SCROLL_UP
        elif is_thumb_down(landmarks_list, is_right_hand):
            self.current_gesture = GestureState.SCROLL_DOWN
        else:
            # Fallback: hand vertical motion with 2 fingers extended
            if index_extended and middle_extended and not ring_extended and not pinky_extended:
                # Already handled as RIGHT_CLICK above, but can add motion detection
                pass
            else:
                # 4. Screenshot detection (open palm -> fist transition)
                is_palm = is_open_palm(landmarks_list)
                is_fist_now = is_fist(landmarks_list)
                
                if self.was_palm_open and is_fist_now:
                    self.current_gesture = GestureState.SCREENSHOT
                elif is_palm:
                    self.was_palm_open = True
                elif not is_palm and not is_fist_now:
                    self.was_palm_open = False
                else:
                    # Default: cursor movement
                    if index_extended:
                        self.current_gesture = GestureState.MOVE
                    else:
                        self.current_gesture = GestureState.IDLE
        
        # Update hand center for scroll fallback
        self.last_hand_center = get_hand_center(landmarks_list)
    
    def _prepare_gesture_data(self, landmarks_list, is_right_hand: bool) -> dict:
        """
        Prepare gesture-specific data (e.g., cursor position).
        
        Args:
            landmarks_list: List of MediaPipe landmarks
            is_right_hand: True if right hand
        
        Returns:
            Dictionary with gesture-specific data
        """
        data = {
            'gesture': self.current_gesture.value,
            'landmarks': landmarks_list,
            'is_right_hand': is_right_hand,
            'hand_center': get_hand_center(landmarks_list),
        }
        
        # For cursor movement, include index finger position
        if self.current_gesture == GestureState.MOVE:
            index_tip = landmarks_list[8]
            data['cursor_x'] = index_tip.x
            data['cursor_y'] = index_tip.y
        
        return data
    
    def get_gesture_state(self) -> GestureState:
        """Get current gesture state."""
        return self.current_gesture
