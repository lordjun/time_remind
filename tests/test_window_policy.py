import unittest

from time_remind.window_policy import (
    should_acknowledge_reminder_before_settings,
    should_show_reminder,
)


class WindowPolicyTests(unittest.TestCase):
    def test_due_reminder_is_suppressed_while_settings_window_is_visible(self):
        self.assertFalse(should_show_reminder(is_due=True, settings_visible=True))

    def test_due_reminder_shows_when_settings_window_is_hidden(self):
        self.assertTrue(should_show_reminder(is_due=True, settings_visible=False))

    def test_opening_settings_from_active_reminder_acknowledges_reminder_first(self):
        self.assertTrue(should_acknowledge_reminder_before_settings(reminder_visible=True))


if __name__ == "__main__":
    unittest.main()
