from __future__ import annotations

from typing import Callable


SoundBackend = Callable[[str, int], object]


def play_alert_sound(backend: SoundBackend | None = None) -> None:
    try:
        import winsound

        play_sound = backend or winsound.PlaySound
        play_sound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except Exception:
        return
