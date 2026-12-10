import tempfile
import unittest
from pathlib import Path

from matplotlib.figure import Figure

from mass_histogram import plot_mass_histogram


class MassHistogramTests(unittest.TestCase):
    def setUp(self):
        # I chose temporary CSVs because the tests should run without the supplied export.
        workspace = self.enterContext(tempfile.TemporaryDirectory())
        self.csv_path = Path(workspace) / "masses.csv"
        self.axes = Figure().subplots()

    def test_blank_mass_is_skipped_and_counts_match_valid_rows(self):
        # I chose a blank between valid rows because it checks that reading continues.
        self.csv_path.write_text(
            "event_id,masses_kDa\n1,10\n2,\n3,20\n4,30\n",
            encoding="utf-8",
        )

        axes = plot_mass_histogram(self.csv_path, ax=self.axes)

        self.assertEqual([bar.get_height() for bar in axes.patches], [2, 1])
        self.assertEqual(sum(bar.get_height() for bar in axes.patches), 3)

    def test_negative_mass_is_counted_below_zero(self):
        # I included zero because it tests which bin owns the boundary.
        self.csv_path.write_text("masses_kDa\n-5\n0\n5\n", encoding="utf-8")

        axes = plot_mass_histogram(self.csv_path, bin_width_kda=10, ax=self.axes)

        bins = [(bar.get_x(), bar.get_height()) for bar in axes.patches]
        self.assertEqual(bins, [(-10, 1), (0, 2)])


if __name__ == "__main__":
    unittest.main()
