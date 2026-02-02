"""
Main entry point for gesture-based desktop control system.
Handles camera capture, gesture detection, and mouse control.
"""

import cv2
import mediapipe as mp
import pyautogui
import time
import os
from datetime import datetime
from src.gesture_engine import GestureEngine, GestureState
from src.mouse_controller import MouseController
from src.utils import normalize_to_screen, smooth_coordinate


class GestureDesktopControl:
    """Main application class for gesture-based desktop control."""
    
    def __init__(self):
        """Initialize the gesture control system."""
        # Core components
        self.gesture_engine = GestureEngine()
        self.mouse_controller = MouseController(enable_failsafe=True)
        
        # Screen info
        self.screen_width, self.screen_height = self.mouse_controller.get_screen_size()
        print(f"Screen resolution: {self.screen_width}x{self.screen_height}")
        
        # Camera setup
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Cannot open camera. Check permissions.")
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Get actual camera resolution
        self.camera_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.camera_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Camera resolution: {self.camera_width}x{self.camera_height}")
        
        # State variables
        self.running = True
        self.paused = False
        self.show_help = True
        
        # Performance metrics
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        
        # Cursor smoothing
        self.smoothed_x = None
        self.smoothed_y = None
        
        # Create screenshots folder if needed
        os.makedirs("screenshots", exist_ok=True)
        
        # Gesture cooldowns (additional to mouse controller)
        self.last_right_click_trigger = 0
        self.right_click_trigger_cooldown = 0.8
        
        self.last_scroll_trigger = 0
        self.scroll_trigger_cooldown = 0.15
        
        self.last_screenshot_trigger = 0
        
        # Multi-hand position tracking for scroll fallback
        self.prev_hand_center = None
    
    def run(self):
        """Main application loop."""
        print("\n" + "="*60)
        print("GESTURE-BASED DESKTOP CONTROL SYSTEM")
        print("="*60)
        print("\nHotkeys:")
        print("  Q - Quit")
        print("  P - Pause/Resume control")
        print("  H - Toggle help text")
        print("  ESC - Emergency stop (pause control)")
        print("\n" + "="*60 + "\n")
        
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                print("Error reading from camera")
                break
            
            # Process frame through gesture engine
            gesture_state, gesture_data = self.gesture_engine.process_frame(frame)
            
            # Handle gestures if not paused
            if not self.paused:
                self._handle_gesture(gesture_state, gesture_data)
            
            # Draw UI overlays
            display_frame = self._draw_overlay(frame, gesture_state, gesture_data)
            
            # Show camera window
            cv2.imshow("Gesture Control - Q to quit, P to pause, H for help", display_frame)
            
            # Handle keyboard input
            self._handle_keyboard_input()
            
            # Update FPS
            self.frame_count += 1
            elapsed = time.time() - self.start_time
            if elapsed > 1.0:
                self.fps = self.frame_count / elapsed
                self.frame_count = 0
                self.start_time = time.time()
        
        self.cleanup()
    
    def _handle_gesture(self, gesture_state: GestureState, gesture_data: dict) -> None:
        """
        Handle detected gesture and perform corresponding action.
        
        Args:
            gesture_state: Detected gesture state
            gesture_data: Dictionary with gesture-specific data
        """
        current_time = time.time()
        
        if gesture_state == GestureState.MOVE:
            # Cursor movement
            if 'cursor_x' in gesture_data and 'cursor_y' in gesture_data:
                norm_x = gesture_data['cursor_x']
                norm_y = gesture_data['cursor_y']
                
                x_pixel, y_pixel = normalize_to_screen(
                    norm_x, norm_y,
                    self.screen_width, self.screen_height,
                    mirror=True
                )
                
                # Apply smoothing
                if self.smoothed_x is None:
                    self.smoothed_x = x_pixel
                    self.smoothed_y = y_pixel
                else:
                    self.smoothed_x = smooth_coordinate(x_pixel, self.smoothed_x, alpha=0.3)
                    self.smoothed_y = smooth_coordinate(y_pixel, self.smoothed_y, alpha=0.3)
                
                self.mouse_controller.move_mouse(int(self.smoothed_x), int(self.smoothed_y))
        
        elif gesture_state == GestureState.PINCH_CLICK:
            # Quick tap (short pinch)
            # This is handled implicitly when pinch is released
            pass
        
        elif gesture_state == GestureState.PINCH_DRAG:
            # Dragging
            if 'cursor_x' in gesture_data and 'cursor_y' in gesture_data:
                norm_x = gesture_data['cursor_x']
                norm_y = gesture_data['cursor_y']
                
                x_pixel, y_pixel = normalize_to_screen(
                    norm_x, norm_y,
                    self.screen_width, self.screen_height,
                    mirror=True
                )
                
                # Start drag if not already dragging
                if not self.mouse_controller.is_dragging:
                    self.mouse_controller.start_drag(x_pixel, y_pixel)
                else:
                    # Continue dragging
                    self.mouse_controller.drag_to(x_pixel, y_pixel)
        
        elif gesture_state == GestureState.RIGHT_CLICK:
            # Right click with cooldown
            if current_time - self.last_right_click_trigger >= self.right_click_trigger_cooldown:
                self.mouse_controller.click(button='right')
                self.last_right_click_trigger = current_time
        
        elif gesture_state == GestureState.SCROLL_UP:
            # Scroll up with cooldown
            if current_time - self.last_scroll_trigger >= self.scroll_trigger_cooldown:
                self.mouse_controller.scroll(direction=1, amount=3)
                self.last_scroll_trigger = current_time
        
        elif gesture_state == GestureState.SCROLL_DOWN:
            # Scroll down with cooldown
            if current_time - self.last_scroll_trigger >= self.scroll_trigger_cooldown:
                self.mouse_controller.scroll(direction=-1, amount=3)
                self.last_scroll_trigger = current_time
        
        elif gesture_state == GestureState.SCREENSHOT:
            # Screenshot on palm->fist transition
            if current_time - self.last_screenshot_trigger >= self.mouse_controller.screenshot_cooldown:
                # Check if screenshots are enabled
                try:
                    from config import ENABLE_SCREENSHOTS
                    if not ENABLE_SCREENSHOTS:
                        print("Screenshots disabled in config.py")
                        self.last_screenshot_trigger = current_time
                        return
                except ImportError:
                    pass
                
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                filepath = f"screenshots/screenshot_{timestamp}.png"
                success = self.mouse_controller.take_screenshot(filepath)
                if success:
                    print(f"Screenshot saved: {filepath}")
                    self.last_screenshot_trigger = current_time
        
        elif gesture_state == GestureState.IDLE:
            # End any active drag
            if self.mouse_controller.is_dragging:
                self.mouse_controller.end_drag()
    
    def _draw_overlay(self, frame, gesture_state: GestureState, gesture_data: dict) -> cv2.Mat:
        """
        Draw visual overlay on frame with gesture info, FPS, and landmarks.
        
        Args:
            frame: OpenCV frame
            gesture_state: Current gesture state
            gesture_data: Gesture-specific data
        
        Returns:
            Frame with overlay drawn
        """
        display_frame = frame.copy()
        h, w, c = display_frame.shape
        
        # Draw FPS
        cv2.putText(
            display_frame,
            f"FPS: {self.fps:.1f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )
        
        # Draw gesture label
        gesture_text = gesture_state.value
        if self.paused:
            gesture_text += " (PAUSED)"
        
        color = (0, 255, 0) if not self.paused else (0, 0, 255)
        cv2.putText(
            display_frame,
            f"Gesture: {gesture_text}",
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )
        
        # Draw hand landmarks if available
        if 'landmarks' in gesture_data:
            landmarks = gesture_data['landmarks']
            self._draw_landmarks(display_frame, landmarks)
        
        # Draw help text if enabled
        if self.show_help:
            self._draw_help_text(display_frame)
        
        return display_frame
    
    def _draw_landmarks(self, frame, landmarks) -> None:
        """
        Draw hand landmarks and connections on frame.
        
        Args:
            frame: OpenCV frame to draw on
            landmarks: MediaPipe hand landmarks
        """
        # MediaPipe hand landmark indices and connections
        HAND_CONNECTIONS = [
            (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),  # Index
            (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
            (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
            (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
        ]
        
        h, w, _ = frame.shape
        
        # Draw connections
        for start, end in HAND_CONNECTIONS:
            if start < len(landmarks) and end < len(landmarks):
                lm_start = landmarks[start]
                lm_end = landmarks[end]
                
                x1, y1 = int(lm_start.x * w), int(lm_start.y * h)
                x2, y2 = int(lm_end.x * w), int(lm_end.y * h)
                
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
        
        # Draw landmarks
        for i, lm in enumerate(landmarks):
            x, y = int(lm.x * w), int(lm.y * h)
            color = (0, 0, 255) if i == 0 else (255, 0, 0)  # Red for wrist, blue for others
            cv2.circle(frame, (x, y), 4, color, -1)
    
    def _draw_help_text(self, frame) -> None:
        """
        Draw help text overlay on frame.
        
        Args:
            frame: OpenCV frame to draw on
        """
        h, w, _ = frame.shape
        
        help_text = [
            "GESTURES:",
            "Index finger up -> Move cursor",
            "Pinch (thumb+index) -> Click/Drag",
            "Two fingers (index+middle) -> Right click",
            "Thumbs up/down -> Scroll",
            "Open palm -> Fist -> Screenshot",
            "",
            "HOTKEYS: Q=Quit, P=Pause, H=Help, ESC=Stop"
        ]
        
        y_offset = h - 200
        for i, text in enumerate(help_text):
            cv2.putText(
                frame,
                text,
                (10, y_offset + i * 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (255, 255, 255),
                1
            )
    
    def _handle_keyboard_input(self) -> None:
        """Handle keyboard input for hotkeys."""
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q') or key == ord('Q'):
            # Quit
            self.running = False
        
        elif key == ord('p') or key == ord('P'):
            # Pause/Resume
            self.paused = not self.paused
            status = "PAUSED" if self.paused else "RESUMED"
            print(f"Control {status}")
        
        elif key == ord('h') or key == ord('H'):
            # Toggle help
            self.show_help = not self.show_help
            status = "ON" if self.show_help else "OFF"
            print(f"Help overlay {status}")
        
        elif key == 27:  # ESC key
            # Emergency stop (pause)
            self.paused = True
            print("EMERGENCY STOP - Control paused")
    
    def cleanup(self) -> None:
        """Clean up resources."""
        print("\nShutting down...")
        
        # End any active drag
        if self.mouse_controller.is_dragging:
            self.mouse_controller.end_drag()
        
        # Release camera
        self.cap.release()
        cv2.destroyAllWindows()
        
        print("Cleanup complete. Goodbye!")


def main():
    """Main entry point."""
    try:
        app = GestureDesktopControl()
        app.run()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
