from __future__ import annotations

from typing import Callable


def format_tray_title(state: str, remaining_seconds: int) -> str:
    minutes, seconds = divmod(max(0, int(remaining_seconds)), 60)
    if state == "cooldown":
        return f"Time Remind - 后台等待中，剩余 {minutes:02d}:{seconds:02d}"
    return f"Time Remind - 计时中，剩余 {minutes:02d}:{seconds:02d}"


class TrayController:
    def __init__(
        self,
        show_settings: Callable[[], None],
        reset_timer: Callable[[], None],
        quit_app: Callable[[], None],
    ) -> None:
        self._show_settings = show_settings
        self._reset_timer = reset_timer
        self._quit_app = quit_app
        self._icon = None

    @property
    def is_available(self) -> bool:
        return self._icon is not None

    def start(self, title: str) -> bool:
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError:
            return False

        image = Image.new("RGBA", (64, 64), (31, 94, 160, 255))
        draw = ImageDraw.Draw(image)
        draw.ellipse((8, 8, 56, 56), fill=(255, 255, 255, 255))
        draw.pieslice((14, 14, 50, 50), start=270, end=360, fill=(31, 94, 160, 255))
        draw.line((32, 32, 32, 18), fill=(31, 94, 160, 255), width=4)
        draw.line((32, 32, 44, 32), fill=(31, 94, 160, 255), width=4)

        menu = pystray.Menu(
            pystray.MenuItem("打开设置", lambda _icon, _item: self._show_settings()),
            pystray.MenuItem("重置计时", lambda _icon, _item: self._reset_timer()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", lambda _icon, _item: self._quit_app()),
        )
        self._icon = pystray.Icon("Time Remind", image, title, menu)
        self._icon.run_detached()
        return True

    def set_title(self, title: str) -> None:
        if self._icon is not None:
            self._icon.title = title

    def stop(self) -> None:
        if self._icon is not None:
            self._icon.stop()
            self._icon = None
