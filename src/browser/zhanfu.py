"""pywinauto-based controller for 站斧 browser."""
import time
import pyautogui
from typing import Optional

from src.anti_detect.humanize import human_move, human_click, human_type, random_pause


class ZhanfuBrowser:
    """Control 站斧 browser via desktop automation (pywinauto/pyautogui)."""

    def __init__(self, config: dict):
        self.config = config
        self.window = None

    def ensure_focused(self, title_keyword: str = "Shopee") -> bool:
        """Find and focus 站斧 browser window containing the keyword."""
        import pygetwindow as gw
        windows = gw.getWindowsWithTitle(title_keyword)
        for w in windows:
            if w.title and title_keyword in w.title:
                try:
                    w.activate()
                    time.sleep(0.5)
                    self.window = w
                    return True
                except Exception:
                    continue
        return False

    def click_text(self, text: str, timeout: float = 10) -> bool:
        """Click on text visible on screen using OCR/image search fallback."""
        try:
            # Try pyautogui's locateOnScreen for known UI elements
            start = time.time()
            while time.time() - start < timeout:
                try:
                    location = pyautogui.locateOnScreen(text, confidence=0.8)
                    if location:
                        center = pyautogui.center(location)
                        human_click(center.x, center.y)
                        return True
                except Exception:
                    pass
                time.sleep(0.5)
        except Exception:
            pass
        return False

    def find_and_click(self, image_path: str, confidence: float = 0.85,
                       timeout: float = 10) -> bool:
        """Find image on screen and click it."""
        start = time.time()
        while time.time() - start < timeout:
            try:
                loc = pyautogui.locateOnScreen(image_path, confidence=confidence)
                if loc:
                    center = pyautogui.center(loc)
                    human_click(center.x, center.y)
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    def click_at(self, x: int, y: int) -> None:
        """Click at absolute screen coordinates."""
        human_click(x, y)

    def type_at(self, x: int, y: int, text: str) -> None:
        """Click at position then type."""
        human_click(x, y)
        time.sleep(0.3)
        human_type(text)

    def scroll_page(self, amount: int = 300) -> None:
        """Scroll the active window."""
        pyautogui.scroll(amount)

    def press_key(self, key: str, times: int = 1) -> None:
        """Press a keyboard key."""
        for _ in range(times):
            pyautogui.press(key)
            time.sleep(0.1)

    def screenshot_region(self, x: int, y: int, w: int, h: int):
        """Take screenshot of a region for debugging."""
        return pyautogui.screenshot(region=(x, y, w, h))

    def wait_for_image(self, image_path: str, timeout: float = 30,
                       confidence: float = 0.85) -> bool:
        """Wait for an image to appear on screen."""
        start = time.time()
        while time.time() - start < timeout:
            try:
                loc = pyautogui.locateOnScreen(image_path, confidence=confidence)
                if loc:
                    return True
            except Exception:
                pass
            time.sleep(1)
        return False

    def get_window_rect(self) -> Optional[tuple]:
        """Get current focused window rectangle (left, top, width, height)."""
        try:
            import pygetwindow as gw
            w = gw.getActiveWindow()
            if w:
                return (w.left, w.top, w.width, w.height)
        except Exception:
            pass
        return None
