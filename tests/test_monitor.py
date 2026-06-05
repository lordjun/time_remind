import unittest

from time_remind.monitor import (
    Monitor,
    center_geometry,
    choose_reminder_monitor,
    is_rect_fullscreen_on_monitor,
)


class MonitorPlacementTests(unittest.TestCase):
    def test_reminder_uses_primary_monitor_when_primary_is_not_fullscreen(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)
        secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

        self.assertEqual(
            choose_reminder_monitor([primary, secondary], primary_has_fullscreen_app=False),
            primary,
        )

    def test_reminder_uses_second_monitor_when_primary_is_fullscreen(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)
        secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

        self.assertEqual(
            choose_reminder_monitor([primary, secondary], primary_has_fullscreen_app=True),
            secondary,
        )

    def test_reminder_uses_primary_monitor_when_fullscreen_detection_fails(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)
        secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

        self.assertEqual(
            choose_reminder_monitor([primary, secondary], primary_has_fullscreen_app=None),
            primary,
        )

    def test_reminder_uses_primary_monitor_when_only_one_exists(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)

        self.assertEqual(
            choose_reminder_monitor([primary], primary_has_fullscreen_app=True),
            primary,
        )

    def test_center_geometry_uses_target_monitor_origin(self):
        secondary = Monitor(left=1920, top=0, right=3840, bottom=1080)

        geometry = center_geometry(width=760, height=360, monitor=secondary)

        self.assertEqual(geometry, "760x360+2500+360")

    def test_rect_covering_monitor_counts_as_fullscreen(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)

        self.assertTrue(is_rect_fullscreen_on_monitor((0, 0, 1920, 1080), primary))

    def test_rect_covering_too_little_monitor_is_not_fullscreen(self):
        primary = Monitor(left=0, top=0, right=1920, bottom=1080)

        self.assertFalse(is_rect_fullscreen_on_monitor((0, 0, 1600, 900), primary))


if __name__ == "__main__":
    unittest.main()
