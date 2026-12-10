import unittest

import numpy as np

from recent_history_buffer import RecentHistoryBuffer


class MinimumTests(unittest.TestCase):
    def test_minimum_after_all_slots_are_written(self):
        # I put the minimum in the middle because it should be independent of write order.
        history = RecentHistoryBuffer(length=3)
        for index, value in enumerate([4.0, -2.0, 6.0]):
            history[index] = value

        self.assertEqual(history.min(), -2.0)

    def test_minimum_changes_when_old_minimum_is_overwritten(self):
        # I made the oldest sample the minimum because evicting it should raise the result.
        history = RecentHistoryBuffer(length=3)
        for index, value in enumerate([-2.0, 4.0, 6.0]):
            history[index] = value
        self.assertEqual(history.min(), -2.0)

        history[3] = 8.0

        self.assertEqual(history.min(), 4.0)

    def test_explicit_fill_contributes_to_minimum(self):
        # I chose a fill below the first write because its effect is then visible in min().
        history = RecentHistoryBuffer(length=3, fill=0.0)
        history[0] = 4.0

        self.assertEqual(history.min(), 0.0)

    def test_default_fill_propagates_nan_until_all_slots_are_written(self):
        # I checked startup before and after a write because untouched slots still hold NaN.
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
        # I tested min() separately from construction because the empty buffer is accepted.
        # For production, I'd reject zero capacity when creating the buffer.
        history = RecentHistoryBuffer(length=0)

        with self.assertRaises(ValueError):
            history.min()

    def test_nan_written_to_full_buffer_propagates(self):
        # I filled both slots first because this isolates a recorded NaN from startup fill.
        # For a production alert, I'd decide what to do when a reading is missing.
        history = RecentHistoryBuffer(length=2)
        history[0] = 1.0
        history[1] = 2.0
        self.assertEqual(history.min(), 1.0)

        history[2] = np.nan

        self.assertTrue(np.isnan(history.min()))

    def test_integer_minimum_with_explicit_fill(self):
        # I used an integer fill because the default NaN cannot be stored as an integer.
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
