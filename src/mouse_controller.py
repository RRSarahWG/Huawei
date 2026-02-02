"""
Mouse control wrapper with safety features and cooldown management.
"""

import pyautogui
import time
from typing import Optional


class MouseController:
    """Wrapper around pyautogui with cooldown management and safety."""
    
    def __init__(self, enable_failsafe: bool = True):
        """
        Initialize mouse controller.
        
        Args:
            enable_failsafe: If True, moving mouse to corner (0,0) stops all actions
        """
        pyautogui.FAILSAFE = enable_failsafe
        
        # Cooldown timers
        self.last_click_time = 0
        self.last_right_click_time = 0
        self.last_scroll_time = 0
        self.last_screenshot_time = 0
        
        # Cooldown durations (seconds)
        self.click_cooldown = 0.4
        self.right_click_cooldown = 0.8
        self.scroll_cooldown = 0.05  # Small cooldown for scroll to prevent spam
        self.screenshot_cooldown = 2.0
        
        # Pinch drag state
        self.is_dragging = False
        self.drag_start_pos = None
    
    def move_mouse(self, x: int, y: int) -> None:
        """
        Move mouse to position.
        
        Args:
            x: X coordinate in pixels
            y: Y coordinate in pixels
        """
        try:
            pyautogui.moveTo(x, y, duration=0.01)
        except Exception as e:
            print(f"Error moving mouse: {e}")
    
    def click(self, button: str = 'left') -> bool:
        """
        Perform a click with cooldown enforcement.
        
        Args:
            button: 'left', 'middle', or 'right'
        
        Returns:
            True if click was performed, False if cooldown prevented it
        """
        current_time = time.time()
        
        if button == 'left':
            if current_time - self.last_click_time >= self.click_cooldown:
                try:
                    pyautogui.click(button='left')
                    self.last_click_time = current_time
                    return True
                except Exception as e:
                    print(f"Error clicking: {e}")
            return False
        
        elif button == 'right':
            if current_time - self.last_right_click_time >= self.right_click_cooldown:
                try:
                    pyautogui.click(button='right')
                    self.last_right_click_time = current_time
                    return True
                except Exception as e:
                    print(f"Error right-clicking: {e}")
            return False
        
        return False
    
    def start_drag(self, x: int, y: int) -> None:
        """
        Start a drag operation (mouse down at position).
        
        Args:
            x: X coordinate in pixels
            y: Y coordinate in pixels
        """
        try:
            pyautogui.moveTo(x, y, duration=0.01)
            pyautogui.mouseDown()
            self.is_dragging = True
            self.drag_start_pos = (x, y)
        except Exception as e:
            print(f"Error starting drag: {e}")
    
    def drag_to(self, x: int, y: int) -> None:
        """
        Continue drag to new position (mouse stays down).
        
        Args:
            x: X coordinate in pixels
            y: Y coordinate in pixels
        """
        if self.is_dragging:
            try:
                pyautogui.moveTo(x, y, duration=0.01)
            except Exception as e:
                print(f"Error dragging: {e}")
    
    def end_drag(self) -> None:
        """End drag operation (mouse up)."""
        if self.is_dragging:
            try:
                pyautogui.mouseUp()
                self.is_dragging = False
                self.drag_start_pos = None
            except Exception as e:
                print(f"Error ending drag: {e}")
    
    def scroll(self, direction: int, amount: int = 3) -> bool:
        """
        Scroll with cooldown enforcement.
        
        Args:
            direction: 1 for scroll up, -1 for scroll down
            amount: Number of scroll units
        
        Returns:
            True if scroll was performed, False if cooldown prevented it
        """
        current_time = time.time()
        
        if current_time - self.last_scroll_time >= self.scroll_cooldown:
            try:
                scroll_amount = amount if direction > 0 else -amount
                pyautogui.scroll(scroll_amount)
                self.last_scroll_time = current_time
                return True
            except Exception as e:
                print(f"Error scrolling: {e}")
        
        return False
    
    def take_screenshot(self, filepath: str) -> bool:
        """
        Take a screenshot with cooldown enforcement.
        
        Args:
            filepath: Path where screenshot should be saved
        
        Returns:
            True if screenshot was taken, False if cooldown prevented it
        """
        current_time = time.time()
        
        if current_time - self.last_screenshot_time >= self.screenshot_cooldown:
            try:
                screenshot = pyautogui.screenshot()
                screenshot.save(filepath)
                self.last_screenshot_time = current_time
                return True
            except Exception as e:
                print(f"Error taking screenshot: {e}")
        
        return False
    
    def get_screen_size(self) -> tuple:
        """
        Get screen dimensions.
        
        Returns:
            (width, height) tuple in pixels
        """
        return pyautogui.size()
    
    def reset_cooldowns(self) -> None:
        """Reset all cooldown timers."""
        self.last_click_time = 0
        self.last_right_click_time = 0
        self.last_scroll_time = 0
        self.last_screenshot_time = 0
