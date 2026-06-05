from __future__ import annotations

import ctypes
import os
from dataclasses import dataclass
from typing import Sequence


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


def choose_reminder_monitor(monitors: Sequence[Monitor]) -> Monitor:
    if not monitors:
        return Monitor(0, 0, 0, 0)
    if len(monitors) >= 2:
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
