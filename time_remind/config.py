from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path


DEFAULT_INTERVAL_MINUTES = 35
MIN_INTERVAL_MINUTES = 1
MAX_INTERVAL_MINUTES = 24 * 60


@dataclass(frozen=True)
class AppConfig:
    interval_minutes: int = DEFAULT_INTERVAL_MINUTES


def default_config_path() -> Path:
    app_data = os.environ.get("APPDATA")
    if app_data:
        return Path(app_data) / "TimeRemind" / "config.json"
    return Path.home() / ".time_remind" / "config.json"


def load_config(path: Path | None = None) -> AppConfig:
    config_path = path or default_config_path()
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return AppConfig()

    interval = _coerce_interval(raw.get("interval_minutes"))
    return AppConfig(interval_minutes=interval)


def save_config(config: AppConfig, path: Path | None = None) -> None:
    config_path = path or default_config_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    data = asdict(AppConfig(interval_minutes=_coerce_interval(config.interval_minutes)))
    config_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _coerce_interval(value: object) -> int:
    try:
        minutes = int(value)
    except (TypeError, ValueError):
        return DEFAULT_INTERVAL_MINUTES
    if MIN_INTERVAL_MINUTES <= minutes <= MAX_INTERVAL_MINUTES:
        return minutes
    return DEFAULT_INTERVAL_MINUTES
