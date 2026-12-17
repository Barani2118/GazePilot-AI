"""Small dependency-free gaze interaction primitives."""
from __future__ import annotations

from typing import Optional
import numpy as np


class DwellDetector:
    """Fire once after gaze remains within a radius for the configured time."""
    def __init__(self, seconds: float = 1.1, radius: int = 38):
        self.seconds, self.radius = seconds, radius
        self.anchor: Optional[tuple[int, int]] = None
        self.started: Optional[float] = None
        self.fired = False

    def update(self, point: tuple[int, int], now: float) -> bool:
        if self.anchor is None:
            self.anchor, self.started, self.fired = point, now, False
            return False
        dx, dy = point[0] - self.anchor[0], point[1] - self.anchor[1]
        if dx * dx + dy * dy > self.radius * self.radius:
            self.anchor, self.started, self.fired = point, now, False
            return False
        if not self.fired and self.started is not None and now - self.started >= self.seconds:
            self.fired = True
            return True
        return False

    def reset(self):
        self.anchor, self.started, self.fired = None, None, False


def clamp(point, width, height):
    return (int(np.clip(float(point[0]), 0, width - 1)),
            int(np.clip(float(point[1]), 0, height - 1)))
