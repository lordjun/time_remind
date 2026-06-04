from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable


Clock = Callable[[], float]


@dataclass
class ReminderScheduler:
    interval_minutes: int = 35
    cooldown_minutes: int = 5
    clock: Clock = time.monotonic
    state: str = field(default="counting", init=False)
    _started_at: float = field(init=False)
    _cooldown_started_at: float | None = field(default=None, init=False)

    def __post_init__(self) -> None:
        self.interval_minutes = self._coerce_minutes(self.interval_minutes, default=35)
        self.cooldown_minutes = self._coerce_minutes(self.cooldown_minutes, default=5)
        self._started_at = self.clock()

    def set_interval_minutes(self, minutes: int) -> None:
        remaining_before_change = self.seconds_until_due()
        new_interval = self._coerce_minutes(minutes, default=self.interval_minutes)
        self.interval_minutes = new_interval

        if self.state != "counting":
            return

        new_interval_seconds = new_interval * 60
        if new_interval_seconds < remaining_before_change:
            self._started_at = self.clock()

    def reset(self) -> None:
        self.state = "counting"
        self._started_at = self.clock()
        self._cooldown_started_at = None

    def acknowledge(self) -> None:
        self.state = "cooldown"
        self._cooldown_started_at = self.clock()

    def tick(self) -> None:
        if self.state != "cooldown" or self._cooldown_started_at is None:
            return

        cooldown_seconds = self.cooldown_minutes * 60
        if self.clock() - self._cooldown_started_at >= cooldown_seconds:
            self.reset()

    def is_due(self) -> bool:
        self.tick()
        if self.state != "counting":
            return False
        return self.clock() - self._started_at >= self.interval_minutes * 60

    def seconds_until_due(self) -> int:
        self.tick()
        if self.state == "cooldown" and self._cooldown_started_at is not None:
            elapsed = self.clock() - self._cooldown_started_at
            return max(0, int(self.cooldown_minutes * 60 - elapsed))

        elapsed = self.clock() - self._started_at
        return max(0, int(self.interval_minutes * 60 - elapsed))

    @staticmethod
    def _coerce_minutes(value: int, default: int) -> int:
        try:
            minutes = int(value)
        except (TypeError, ValueError):
            return default
        return minutes if minutes > 0 else default
