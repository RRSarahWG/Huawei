"""
Utility functions for gesture detection and hand processing.
"""

import math
import numpy as np
from typing import Tuple, Optional


def distance(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean distance between two points.
    
    Args:
        point1: (x, y) tuple
        point2: (x, y) tuple
    
    Returns:
        Distance as float
    """
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def get_finger_extended(
    tip_landmark,
    pip_landmark,
    dip_landmark,
    is_right_hand: bool
) -> bool:
    """
    Determine if a finger is extended.
    
    A finger is considered extended if the tip is above the PIP joint
    (in y-coordinate, considering that MediaPipe uses normalized coords
    where y=0 is top and y=1 is bottom).
    
    Args:
        tip_landmark: Landmark for finger tip
        pip_landmark: Landmark for PIP joint
        dip_landmark: Landmark for DIP joint
        is_right_hand: True if right hand, False if left
    
    Returns:
        True if finger is extended, False otherwise
    """
    # Simple check: tip should be above PIP (smaller y value)
    # Add a small margin to avoid noise
    margin = 0.02
    return tip_landmark.y < pip_landmark.y - margin


def smooth_coordinate(
    current: float,
    previous: float,
    alpha: float = 0.3
) -> float:
    """
    Apply exponential moving average (EMA) smoothing to reduce jitter.
    
    Args:
        current: Current raw value
        previous: Previous smoothed value
        alpha: Smoothing factor (0.0-1.0). Lower = more smoothing.
    
    Returns:
        Smoothed value
    """
    if previous is None:
        return current
    return alpha * current + (1 - alpha) * previous


def is_pinch(
    thumb_tip,
    index_tip,
    threshold: float = 0.05
) -> bool:
    """
    Detect if thumb and index finger are pinching (very close together).
    
    Args:
        thumb_tip: Thumb tip landmark (x, y normalized)
        index_tip: Index finger tip landmark (x, y normalized)
        threshold: Distance threshold for pinch (default 0.05 normalized coords)
    
    Returns:
        True if pinching, False otherwise
    """
    dist = distance((thumb_tip.x, thumb_tip.y), (index_tip.x, index_tip.y))
    return dist < threshold


def get_hand_center(landmarks) -> Tuple[float, float]:
    """
    Calculate the center of the hand based on all landmarks.
    
    Args:
        landmarks: List of 21 MediaPipe hand landmarks
    
    Returns:
        (x, y) tuple of normalized center coordinates
    """
    if not landmarks:
        return (0.5, 0.5)
    
    x_coords = [lm.x for lm in landmarks]
    y_coords = [lm.y for lm in landmarks]
    
    return (sum(x_coords) / len(x_coords), sum(y_coords) / len(y_coords))


def is_thumb_up(hand_landmarks, is_right_hand: bool) -> bool:
    """
    Detect if hand is showing thumbs-up gesture.
    
    Uses relative position of thumb tip to thumb IP and wrist,
    checking if thumb is pointing upward.
    
    Args:
        hand_landmarks: MediaPipe hand landmarks (21 points)
        is_right_hand: True if right hand
    
    Returns:
        True if thumbs-up, False otherwise
    """
    if not hand_landmarks or len(hand_landmarks) < 21:
        return False
    
    # MediaPipe indices:
    # 0: wrist, 1-4: thumb, 5-8: index, 9-12: middle, 13-16: ring, 17-20: pinky
    thumb_tip = hand_landmarks[4]      # Thumb tip
    thumb_ip = hand_landmarks[3]       # Thumb IP joint
    thumb_mcp = hand_landmarks[2]      # Thumb MCP joint
    wrist = hand_landmarks[0]          # Wrist
    
    # Thumb up: tip should be significantly above IP (strict)
    thumb_extended = thumb_tip.y < thumb_ip.y - 0.08
    
    # Thumb should be elevated relative to wrist (very strict)
    wrist_raised = thumb_mcp.y < wrist.y - 0.15
    
    # Check that index finger is NOT extended (to distinguish from peace sign)
    index_tip = hand_landmarks[8]
    index_pip = hand_landmarks[6]
    index_not_extended = index_tip.y > index_pip.y
    
    return thumb_extended and wrist_raised and index_not_extended


def is_thumb_down(hand_landmarks, is_right_hand: bool) -> bool:
    """
    Detect if hand is showing thumbs-down gesture.
    
    Args:
        hand_landmarks: MediaPipe hand landmarks (21 points)
        is_right_hand: True if right hand
    
    Returns:
        True if thumbs-down, False otherwise
    """
    if not hand_landmarks or len(hand_landmarks) < 21:
        return False
    
    thumb_tip = hand_landmarks[4]
    thumb_ip = hand_landmarks[3]
    thumb_mcp = hand_landmarks[2]
    wrist = hand_landmarks[0]
    
    # Thumbs down: tip should be below IP (strict)
    thumb_extended = thumb_tip.y > thumb_ip.y + 0.08
    
    # Wrist should be above thumb MCP (very strict)
    wrist_raised = wrist.y < thumb_mcp.y - 0.15
    
    # Check that index finger is NOT extended
    index_tip = hand_landmarks[8]
    index_pip = hand_landmarks[6]
    index_not_extended = index_tip.y > index_pip.y
    
    return thumb_extended and wrist_raised and index_not_extended


def get_hand_vertical_velocity(
    prev_center: Optional[Tuple[float, float]],
    curr_center: Tuple[float, float]
) -> float:
    """
    Calculate vertical velocity of hand center (for scroll fallback).
    
    Args:
        prev_center: Previous frame's hand center (x, y)
        curr_center: Current frame's hand center (x, y)
    
    Returns:
        Vertical velocity (positive = moving down, negative = moving up)
    """
    if prev_center is None:
        return 0.0
    
    return curr_center[1] - prev_center[1]


def is_open_palm(hand_landmarks) -> bool:
    """
    Detect if hand is an open palm (all 4 fingers extended).
    
    Args:
        hand_landmarks: MediaPipe hand landmarks (21 points)
    
    Returns:
        True if open palm, False otherwise
    """
    if not hand_landmarks or len(hand_landmarks) < 21:
        return False
    
    # Check if index, middle, ring, pinky are all extended
    # Index: 5-8, Middle: 9-12, Ring: 13-16, Pinky: 17-20
    
    index_extended = hand_landmarks[8].y < hand_landmarks[6].y - 0.02
    middle_extended = hand_landmarks[12].y < hand_landmarks[10].y - 0.02
    ring_extended = hand_landmarks[16].y < hand_landmarks[14].y - 0.02
    pinky_extended = hand_landmarks[20].y < hand_landmarks[18].y - 0.02
    
    return index_extended and middle_extended and ring_extended and pinky_extended


def is_fist(hand_landmarks) -> bool:
    """
    Detect if hand is a closed fist (no fingers extended).
    
    Args:
        hand_landmarks: MediaPipe hand landmarks (21 points)
    
    Returns:
        True if fist, False otherwise
    """
    if not hand_landmarks or len(hand_landmarks) < 21:
        return False
    
    # Check if all fingers are folded
    index_extended = hand_landmarks[8].y < hand_landmarks[6].y - 0.02
    middle_extended = hand_landmarks[12].y < hand_landmarks[10].y - 0.02
    ring_extended = hand_landmarks[16].y < hand_landmarks[14].y - 0.02
    pinky_extended = hand_landmarks[20].y < hand_landmarks[18].y - 0.02
    
    # Fist is when most/all fingers are NOT extended
    extended_count = sum([index_extended, middle_extended, ring_extended, pinky_extended])
    return extended_count == 0


def normalize_to_screen(
    norm_x: float,
    norm_y: float,
    screen_width: int,
    screen_height: int,
    mirror: bool = True
) -> Tuple[int, int]:
    """
    Convert normalized coordinates (0-1) to screen pixel coordinates.
    
    Args:
        norm_x: Normalized x (0.0-1.0)
        norm_y: Normalized y (0.0-1.0)
        screen_width: Screen width in pixels
        screen_height: Screen height in pixels
        mirror: If True, flip x-coordinate (for mirrored camera preview)
    
    Returns:
        (x_pixel, y_pixel) tuple clamped to screen bounds
    """
    if mirror:
        norm_x = 1.0 - norm_x
    
    x_pixel = int(norm_x * screen_width)
    y_pixel = int(norm_y * screen_height)
    
    # Clamp to screen bounds
    x_pixel = max(0, min(x_pixel, screen_width - 1))
    y_pixel = max(0, min(y_pixel, screen_height - 1))
    
    return (x_pixel, y_pixel)
