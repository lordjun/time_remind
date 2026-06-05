import unittest

from time_remind.audio import play_alert_sound


class AudioTests(unittest.TestCase):
    def test_alert_sound_swallows_backend_errors(self):
        def failing_backend(_alias, _flags):
            raise OSError("audio unavailable")

        play_alert_sound(backend=failing_backend)


if __name__ == "__main__":
    unittest.main()
