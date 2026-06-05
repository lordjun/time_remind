import unittest

from time_remind.monitor import Monitor, center_geometry, choose_reminder_monitor


class MonitorPlacementTests(unittest.TestCase):
    def test_reminder_prefers_second_monitor_when_available(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)
        secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

        self.assertEqual(choose_reminder_monitor([primary, secondary]), secondary)

    def test_reminder_uses_primary_monitor_when_only_one_exists(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)

        self.assertEqual(choose_reminder_monitor([primary]), primary)

    def test_center_geometry_uses_target_monitor_origin(self):
        secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

        geometry = center_geometry(width=760, height=360, monitor=secondary)

        self.assertEqual(geometry, "760x360+2500+360")


if __name__ == "__main__":
    unittest.main()
