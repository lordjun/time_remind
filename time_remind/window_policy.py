from __future__ import annotations


def should_show_reminder(is_due: bool, settings_visible: bool) -> bool:
    return is_due and not settings_visible


def should_acknowledge_reminder_before_settings(reminder_visible: bool) -> bool:
    return reminder_visible
