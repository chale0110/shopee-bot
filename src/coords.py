"""Shared coordinate loader."""
import json
import os
from typing import Optional, Tuple

_cache: dict = {}


def load_calibration() -> dict:
    global _cache
    if _cache:
        return _cache
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "calibration.json")
    if os.path.exists(path):
        with open(path) as f:
            raw = json.load(f)
        _cache = {k: tuple(v) if isinstance(v, list) else v for k, v in raw.items()}
    return _cache


def get_coord(label: str, fallback: Optional[Tuple[int, int]] = None) -> Optional[Tuple[int, int]]:
    coords = load_calibration()
    return coords.get(label, fallback)
