from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox, ttk

from time_remind.audio import play_alert_sound
from time_remind.config import AppConfig, load_config, save_config
from time_remind.monitor import (
    Monitor,
    center_geometry,
    choose_reminder_monitor,
    get_monitors,
    primary_has_fullscreen_app,
)
from time_remind.scheduler import ReminderScheduler
from time_remind.tray import TrayController, format_tray_title
from time_remind.window_policy import (
    should_acknowledge_reminder_before_settings,
    should_show_reminder,
)


POLL_MS = 1000
REMINDER_WIDTH = 1100
REMINDER_HEIGHT = 620
SETTINGS_WIDTH = 360
SETTINGS_HEIGHT = 145


class TimeRemindApp:
    def __init__(self) -> None:
        self.config = load_config()
        self.scheduler = ReminderScheduler(interval_minutes=self.config.interval_minutes)
        self.root = tk.Tk()
        self.root.title("Time Remind")
        self.root.withdraw()
        self.root.protocol("WM_DELETE_WINDOW", self.hide_settings)

        self.reminder_window: tk.Toplevel | None = None
        self.settings_window: tk.Toplevel | None = None
        self._window_monitor: Monitor | None = None
        self.interval_var = tk.StringVar(value=str(self.config.interval_minutes))
        self.status_var = tk.StringVar()
        self.tray = TrayController(
            show_settings=lambda: self.root.after(0, self.show_settings),
            reset_timer=lambda: self.root.after(0, self.reset_timer),
            quit_app=lambda: self.root.after(0, self.quit_app),
        )

        self._build_settings_window()
        self.tray.start(self._tray_title())
        self._poll()

    def run(self) -> None:
        self.root.mainloop()

    def quit_app(self) -> None:
        self.tray.stop()
        self.root.destroy()

    def _poll(self) -> None:
        if should_show_reminder(self.scheduler.is_due(), self._settings_is_visible()):
            self.show_reminder()
        self._update_status()
        self.root.after(POLL_MS, self._poll)

    def show_reminder(self) -> None:
        if self.reminder_window is not None and self.reminder_window.winfo_exists():
            self._raise_window(self.reminder_window)
            return

        self._window_monitor = self._preferred_monitor()
        window = tk.Toplevel(self.root)
        self.reminder_window = window
        window.title("时间已到")
        window.resizable(False, False)
        window.attributes("-topmost", True)
        window.protocol("WM_DELETE_WINDOW", self.acknowledge_reminder)
        window.grid_rowconfigure(0, weight=1)
        window.grid_columnconfigure(0, weight=1)

        style = ttk.Style(window)
        style.configure("Reminder.TButton", font=("Microsoft YaHei UI", 20), padding=(24, 18))

        frame = ttk.Frame(window, padding=56)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_rowconfigure(4, weight=1)
        for column in range(3):
            frame.grid_columnconfigure(column, weight=1, uniform="reminder_buttons")

        ttk.Label(frame, text="时间已到", font=("Microsoft YaHei UI", 46, "bold")).grid(
            row=1, column=0, columnspan=3, pady=(0, 28)
        )
        ttk.Label(
            frame,
            text=f"已经计时 {self.scheduler.interval_minutes} 分钟。",
            font=("Microsoft YaHei UI", 26),
        ).grid(
            row=2, column=0, columnspan=3, pady=(0, 54)
        )
        ttk.Button(
            frame,
            text="我知道了",
            command=self.acknowledge_reminder,
            style="Reminder.TButton",
        ).grid(
            row=3, column=0, padx=(0, 18), sticky="ew"
        )
        ttk.Button(
            frame,
            text="设置",
            command=self.show_settings,
            style="Reminder.TButton",
        ).grid(
            row=3, column=1, padx=18, sticky="ew"
        )
        ttk.Button(
            frame,
            text="重置计时",
            command=self.reset_timer,
            style="Reminder.TButton",
        ).grid(
            row=3, column=2, padx=(18, 0), sticky="ew"
        )

        self._center_window(window, width=REMINDER_WIDTH, height=REMINDER_HEIGHT, monitor=self._window_monitor)
        self._raise_window(window)
        play_alert_sound()

    def acknowledge_reminder(self) -> None:
        self.scheduler.acknowledge()
        if self.reminder_window is not None and self.reminder_window.winfo_exists():
            self.reminder_window.destroy()
        self.reminder_window = None

    def reset_timer(self) -> None:
        self.scheduler.reset()
        if self.reminder_window is not None and self.reminder_window.winfo_exists():
            self.reminder_window.destroy()
        self.reminder_window = None
        self._update_status()

    def show_settings(self) -> None:
        if should_acknowledge_reminder_before_settings(self._reminder_is_visible()):
            self.acknowledge_reminder()
        if self.settings_window is None or not self.settings_window.winfo_exists():
            self._build_settings_window()
        self.settings_window.deiconify()
        self._center_window(
            self.settings_window,
            width=SETTINGS_WIDTH,
            height=SETTINGS_HEIGHT,
            monitor=self._target_monitor(),
        )
        self._raise_window(self.settings_window)

    def hide_settings(self) -> None:
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.withdraw()

    def save_interval(self) -> None:
        try:
            minutes = int(self.interval_var.get())
        except ValueError:
            messagebox.showerror("设置无效", "请输入正整数分钟数。", parent=self.settings_window)
            return

        if minutes < 1 or minutes > 24 * 60:
            messagebox.showerror("设置无效", "提醒时间必须在 1 到 1440 分钟之间。", parent=self.settings_window)
            return

        self.config = AppConfig(interval_minutes=minutes)
        save_config(self.config)
        self.scheduler.set_interval_minutes(minutes)
        self._update_status()
        self.hide_settings()

        if self.scheduler.is_due():
            self.show_reminder()

    def _build_settings_window(self) -> None:
        window = tk.Toplevel(self.root)
        self.settings_window = window
        window.title("Time Remind 设置")
        window.resizable(False, False)
        window.protocol("WM_DELETE_WINDOW", self.hide_settings)

        frame = ttk.Frame(window, padding=18)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="提醒间隔 T（分钟）").grid(row=0, column=0, sticky="w")
        entry = ttk.Entry(frame, width=10, textvariable=self.interval_var)
        entry.grid(row=0, column=1, padx=(10, 0), sticky="w")

        ttk.Label(frame, textvariable=self.status_var).grid(
            row=1, column=0, columnspan=3, sticky="w", pady=(12, 12)
        )

        ttk.Button(frame, text="保存", command=self.save_interval).grid(row=2, column=0, sticky="ew")
        ttk.Button(frame, text="重置计时", command=self.reset_timer).grid(
            row=2, column=1, padx=8, sticky="ew"
        )
        ttk.Button(frame, text="隐藏", command=self.hide_settings).grid(row=2, column=2, sticky="ew")

        window.withdraw()
        self._update_status()

    def _update_status(self) -> None:
        remaining = self.scheduler.seconds_until_due()
        minutes, seconds = divmod(remaining, 60)
        if self.scheduler.state == "cooldown":
            self.status_var.set(f"后台等待中：{minutes:02d}:{seconds:02d} 后重新开始计时")
        else:
            self.status_var.set(f"当前计时中：{minutes:02d}:{seconds:02d} 后提醒")
        self.tray.set_title(self._tray_title())

    def _tray_title(self) -> str:
        return format_tray_title(self.scheduler.state, self.scheduler.seconds_until_due())

    def _reminder_is_visible(self) -> bool:
        return self.reminder_window is not None and self.reminder_window.winfo_exists()

    def _settings_is_visible(self) -> bool:
        return (
            self.settings_window is not None
            and self.settings_window.winfo_exists()
            and self.settings_window.state() != "withdrawn"
        )

    def _preferred_monitor(self) -> Monitor:
        monitors = get_monitors(self.root.winfo_screenwidth(), self.root.winfo_screenheight())
        return choose_reminder_monitor(monitors, primary_has_fullscreen_app(monitors))

    def _target_monitor(self) -> Monitor:
        if self._window_monitor is None:
            self._window_monitor = self._preferred_monitor()
        return self._window_monitor

    def _raise_window(self, window: tk.Toplevel) -> None:
        window.deiconify()
        window.lift()
        window.focus_force()
        window.after(200, lambda: window.attributes("-topmost", False))
        window.after(250, lambda: window.attributes("-topmost", True))

    def _center_window(self, window: tk.Toplevel, width: int, height: int, monitor: Monitor) -> None:
        window.geometry(center_geometry(width, height, monitor))


def main() -> None:
    app = TimeRemindApp()
    if "--settings" in sys.argv:
        app.show_settings()
    app.run()


if __name__ == "__main__":
    main()
