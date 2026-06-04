import unittest

from time_remind.tray import format_tray_title


class TrayTitleTests(unittest.TestCase):
    def test_counting_status_includes_remaining_time(self):
        title = format_tray_title("counting", 12 * 60 + 3)

        self.assertEqual(title, "Time Remind - 计时中，剩余 12:03")

    def test_cooldown_status_includes_wait_time(self):
        title = format_tray_title("cooldown", 4 * 60)

        self.assertEqual(title, "Time Remind - 后台等待中，剩余 04:00")


if __name__ == "__main__":
    unittest.main()
