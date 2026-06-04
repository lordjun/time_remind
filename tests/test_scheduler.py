import unittest

from time_remind.scheduler import ReminderScheduler


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class ReminderSchedulerTests(unittest.TestCase):
    def test_default_interval_is_due_after_35_minutes(self):
        clock = FakeClock()
        scheduler = ReminderScheduler(clock=clock)

        clock.advance(35 * 60 - 1)
        self.assertFalse(scheduler.is_due())

        clock.advance(1)
        self.assertTrue(scheduler.is_due())

    def test_changing_interval_does_not_reset_elapsed_time(self):
        clock = FakeClock()
        scheduler = ReminderScheduler(clock=clock)

        clock.advance(20 * 60)
        scheduler.set_interval_minutes(15)

        self.assertTrue(scheduler.is_due())

    def test_shorter_interval_than_remaining_time_caps_remaining_time_to_new_interval(self):
        clock = FakeClock()
        scheduler = ReminderScheduler(clock=clock)

        clock.advance(5 * 60)
        scheduler.set_interval_minutes(10)

        self.assertEqual(scheduler.seconds_until_due(), 10 * 60)

        clock.advance(10 * 60 - 1)
        self.assertFalse(scheduler.is_due())

        clock.advance(1)
        self.assertTrue(scheduler.is_due())

    def test_interval_change_still_triggers_when_elapsed_time_exceeds_new_interval(self):
        clock = FakeClock()
        scheduler = ReminderScheduler(clock=clock)

        clock.advance(30 * 60)
        scheduler.set_interval_minutes(10)

        self.assertTrue(scheduler.is_due())

    def test_reset_restarts_current_interval(self):
        clock = FakeClock()
        scheduler = ReminderScheduler(clock=clock)

        clock.advance(34 * 60)
        scheduler.reset()
        clock.advance(34 * 60)

        self.assertFalse(scheduler.is_due())

        clock.advance(60)
        self.assertTrue(scheduler.is_due())

    def test_acknowledge_hides_reminder_and_waits_five_minutes_before_restarting(self):
        clock = FakeClock()
        scheduler = ReminderScheduler(clock=clock)

        clock.advance(35 * 60)
        self.assertTrue(scheduler.is_due())

        scheduler.acknowledge()
        self.assertFalse(scheduler.is_due())
        self.assertEqual(scheduler.state, "cooldown")

        clock.advance(5 * 60 - 1)
        scheduler.tick()
        self.assertEqual(scheduler.state, "cooldown")

        clock.advance(1)
        scheduler.tick()
        self.assertEqual(scheduler.state, "counting")
        self.assertFalse(scheduler.is_due())


if __name__ == "__main__":
    unittest.main()
