from __future__ import annotations

import ctypes
import os
from dataclasses import dataclass
from typing import Sequence


WindowRect = tuple[int, int, int, int]


@dataclass(frozen=True)
class Monitor:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top


def get_monitors(fallback_width: int, fallback_height: int) -> list[Monitor]:
    if os.name != "nt":
        return [Monitor(0, 0, fallback_width, fallback_height)]

    monitors: list[Monitor] = []

    def callback(_monitor, _dc, rect_pointer, _data):
        rect = rect_pointer.contents
        monitors.append(Monitor(rect.left, rect.top, rect.right, rect.bottom))
        return 1

    try:
        monitor_enum_proc = ctypes.WINFUNCTYPE(
            ctypes.c_int,
            ctypes.c_ulong,
            ctypes.c_ulong,
            ctypes.POINTER(_Rect),
            ctypes.c_double,
        )
        ctypes.windll.user32.EnumDisplayMonitors(
            0,
            0,
            monitor_enum_proc(callback),
            0,
        )
    except (AttributeError, OSError):
        monitors = []

    return monitors or [Monitor(0, 0, fallback_width, fallback_height)]


def primary_has_fullscreen_app(monitors: Sequence[Monitor]) -> bool | None:
    if not monitors:
        return None

    rect = get_foreground_window_rect()
    if rect is None:
        return None
    return is_rect_fullscreen_on_monitor(rect, monitors[0])


def get_foreground_window_rect() -> WindowRect | None:
    if os.name != "nt":
        return None

    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return None

        rect = _Rect()
        if not ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return None
    except (AttributeError, OSError):
        return None

    return rect.left, rect.top, rect.right, rect.bottom


def is_rect_fullscreen_on_monitor(
    rect: WindowRect,
    monitor: Monitor,
    coverage_threshold: float = 0.95,
) -> bool:
    left, top, right, bottom = rect
    intersection_left = max(left, monitor.left)
    intersection_top = max(top, monitor.top)
    intersection_right = min(right, monitor.right)
    intersection_bottom = min(bottom, monitor.bottom)

    intersection_width = max(0, intersection_right - intersection_left)
    intersection_height = max(0, intersection_bottom - intersection_top)
    monitor_area = monitor.width * monitor.height
    if monitor_area <= 0:
        return False

    coverage = (intersection_width * intersection_height) / monitor_area
    return coverage >= coverage_threshold


def choose_reminder_monitor(
    monitors: Sequence[Monitor],
    primary_has_fullscreen_app: bool | None = None,
) -> Monitor:
    if not monitors:
        return Monitor(0, 0, 0, 0)
    if primary_has_fullscreen_app is True and len(monitors) >= 2:
        return monitors[1]
    return monitors[0]


def center_geometry(width: int, height: int, monitor: Monitor) -> str:
    x = monitor.left + int((monitor.width - width) / 2)
    y = monitor.top + int((monitor.height - height) / 2)
    return f"{width}x{height}+{x}+{y}"


class _Rect(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]
