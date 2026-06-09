"""Human-like mouse and keyboard operations for anti-detection."""
import random
import time
import math
from typing import Tuple, Optional
import pyautogui

# Disable pyautogui fail-safe (corner abort) for automation
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0


def _bezier_curve(p0: Tuple[int, int], p1: Tuple[int, int], p2: Tuple[int, int],
                  steps: int = 30) -> list:
    """Generate points along a quadratic bezier curve."""
    points = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        points.append((int(x), int(y)))
    return points


def human_move(target_x: int, target_y: int,
               speed_min: float = 0.3, speed_max: float = 0.8) -> None:
    """Move mouse to target with human-like bezier curve."""
    start_x, start_y = pyautogui.position()

    # Random control point offset
    cx = random.randint(min(start_x, target_x), max(start_x, target_x))
    cy = random.randint(min(start_y, target_y), max(start_y, target_y))
    # Add slight overshoot randomness
    cx += random.randint(-100, 100)
    cy += random.randint(-100, 100)

    curve = _bezier_curve((start_x, start_y), (cx, cy), (target_x, target_y))
    step_delay = random.uniform(speed_min, speed_max) / len(curve)

    for x, y in curve:
        pyautogui.moveTo(x, y)
        time.sleep(step_delay)


def human_click(x: Optional[int] = None, y: Optional[int] = None,
                delay_min: float = 0.2, delay_max: float = 0.8) -> None:
    """Click with random pre/post delays."""
    if x is not None and y is not None:
        human_move(x, y)

    time.sleep(random.uniform(delay_min, delay_max))
    pyautogui.click()
    time.sleep(random.uniform(delay_min, delay_max))


def human_double_click(x: Optional[int] = None, y: Optional[int] = None) -> None:
    """Double-click with human-like timing."""
    if x is not None and y is not None:
        human_move(x, y)

    time.sleep(random.uniform(0.1, 0.3))
    pyautogui.doubleClick()
    time.sleep(random.uniform(0.2, 0.5))


def human_type(text: str, speed_min: int = 50, speed_max: int = 150) -> None:
    """Type text with random per-character delays."""
    for char in text:
        pyautogui.typewrite(char)
        time.sleep(random.uniform(speed_min, speed_max) / 1000)


def human_scroll(clicks: int = 3, direction: str = "down") -> None:
    """Scroll with human-like pauses between clicks."""
    for _ in range(abs(clicks)):
        pyautogui.scroll(-1 if direction == "down" else 1)
        time.sleep(random.uniform(0.05, 0.2))


def random_pause(chance: float = 0.1, min_sec: int = 5, max_sec: int = 30) -> None:
    """Randomly pause to simulate human breaks."""
    if random.random() < chance:
        duration = random.randint(min_sec, max_sec)
        time.sleep(duration)


def human_tab(count: int = 1) -> None:
    """Press Tab key with human-like timing."""
    for _ in range(count):
        pyautogui.press("tab")
        time.sleep(random.uniform(0.1, 0.3))


def human_enter() -> None:
    """Press Enter with slight delay."""
    time.sleep(random.uniform(0.1, 0.3))
    pyautogui.press("enter")
    time.sleep(random.uniform(0.2, 0.5))


def human_shortcut(*keys: str) -> None:
    """Press keyboard shortcut with human timing."""
    time.sleep(random.uniform(0.1, 0.2))
    pyautogui.hotkey(*keys)
    time.sleep(random.uniform(0.1, 0.3))
