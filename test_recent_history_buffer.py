import unittest

import numpy as np

from recent_history_buffer import RecentHistoryBuffer


class MinimumTests(unittest.TestCase):
    def test_minimum_after_all_slots_are_written(self):
        history = RecentHistoryBuffer(length=3)
        for index, value in enumerate([4.0, -2.0, 6.0]):
            history[index] = value

        self.assertEqual(history.min(), -2.0)

    def test_minimum_changes_when_old_minimum_is_overwritten(self):
        history = RecentHistoryBuffer(length=3)
        for index, value in enumerate([-2.0, 4.0, 6.0]):
            history[index] = value
        self.assertEqual(history.min(), -2.0)

        history[3] = 8.0

        self.assertEqual(history.min(), 4.0)

    def test_explicit_fill_contributes_to_minimum(self):
        history = RecentHistoryBuffer(length=3, fill=0.0)
        history[0] = 4.0

        self.assertEqual(history.min(), 0.0)

    def test_default_fill_propagates_nan_until_all_slots_are_written(self):
        # Capture the current behaviour so a startup-policy change is deliberate.
        history = RecentHistoryBuffer(length=3)
        self.assertTrue(np.isnan(history.min()))

        history[0] = 4.0

        self.assertTrue(np.isnan(history.min()))

    def test_single_slot_minimum_is_latest_write(self):
        history = RecentHistoryBuffer(length=1)
        history[0] = -2.0
        self.assertEqual(history.min(), -2.0)

        history[1] = 4.0

        self.assertEqual(history.min(), 4.0)

    def test_minimum_of_zero_capacity_buffer_raises(self):
        history = RecentHistoryBuffer(length=0)

        with self.assertRaises(ValueError):
            history.min()

    def test_nan_written_to_full_buffer_propagates(self):
        history = RecentHistoryBuffer(length=2)
        history[0] = 1.0
        history[1] = 2.0
        self.assertEqual(history.min(), 1.0)

        history[2] = np.nan

        self.assertTrue(np.isnan(history.min()))

    def test_integer_minimum_with_explicit_fill(self):
        history = RecentHistoryBuffer(length=2, dtype=np.int64, fill=10)
        history[0] = 12
        self.assertEqual(history.min(), 10)

        history[1] = -4

        minimum = history.min()
        self.assertEqual(minimum, -4)
        self.assertIsInstance(minimum, np.int64)

    def test_integer_dtype_with_default_fill_raises(self):
        with self.assertRaises(ValueError):
            RecentHistoryBuffer(length=2, dtype=np.int64)


if __name__ == "__main__":
    unittest.main()
