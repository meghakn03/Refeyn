"""Plot the particle masses exported by DiscoverMP."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes


# Matplotlib creates one bar per bin, so cap the work before allocating edges.
MAX_HISTOGRAM_BINS = 10_000


def _read_masses(csv_path: str | Path) -> list[float]:
    masses = []
    # I chose utf-8-sig because it also accepts exports with a UTF-8 byte-order mark.
    with open(csv_path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        mass_column_count = (reader.fieldnames or []).count("masses_kDa")
        if mass_column_count == 0:
            raise ValueError("The CSV must contain a masses_kDa column.")
        if mass_column_count > 1:
            raise ValueError("The CSV must contain only one masses_kDa column.")
        for row in reader:
            raw_mass = (row["masses_kDa"] or "").strip()
            # I chose to skip blanks because those rows contain no fitted mass.
            if not raw_mass:
                continue
            # I chose to report invalid values with a line number because silently
            # skipping them could hide a problem in the export.
            # In production, I'd log rejected rows if imports were allowed to continue.
            try:
                mass = float(raw_mass)
            except ValueError as error:
                raise ValueError(f"Invalid mass on CSV line {reader.line_num}.") from error
            if not math.isfinite(mass):
                raise ValueError(f"Non-finite mass on CSV line {reader.line_num}.")
            masses.append(mass)

    if not masses:
        raise ValueError("The CSV contains no particle masses.")
    return masses


def plot_mass_histogram(
    csv_path: str | Path,
    *,
    bin_width_kda: float = 25,
    ax: Axes | None = None,
) -> Axes:
    """Plot counts per mass bin and return the axes for saving or annotation."""
    # I chose 25 kDa by default because 50 kDa bins obscure the dip between
    # the two low-mass peaks in the supplied sample.
    # If I compared several runs, I'd use the same bin edges for all of them.
    if not math.isfinite(bin_width_kda) or bin_width_kda <= 0:
        raise ValueError("Bin width must be finite and positive.")
    return _draw_mass_histogram(_read_masses(csv_path), bin_width_kda, ax)


def _draw_mass_histogram(
    masses: list[float], bin_width_kda: float, ax: Axes | None
) -> Axes:
    bin_width_kda = float(bin_width_kda)
    # I chose to align bins at zero because it keeps negative and non-negative
    # fitted masses in separate bins without removing either from the plot.
    min_mass = min(masses)
    max_mass = max(masses)
    scaled_min = min_mass / bin_width_kda
    scaled_max = max_mass / bin_width_kda
    if not math.isfinite(scaled_min) or not math.isfinite(scaled_max):
        raise ValueError("Masses are too large for the requested bin width.")

    first = math.floor(scaled_min)
    last = math.floor(scaled_max) + 1
    # Division and multiplication can round in different directions at a bin edge.
    if first * bin_width_kda > min_mass:
        first -= 1
    if last * bin_width_kda < max_mass:
        last += 1
    if last - first > MAX_HISTOGRAM_BINS:
        raise ValueError(
            f"The histogram would exceed {MAX_HISTOGRAM_BINS:,} bins. "
            "Choose a larger bin width."
        )

    edges = [index * bin_width_kda for index in range(first, last + 1)]
    if not all(
        math.isfinite(left) and math.isfinite(right) and left < right
        for left, right in zip(edges, edges[1:])
    ):
        raise ValueError("The requested bin width cannot produce distinct finite edges.")
    if edges[0] > min_mass or edges[-1] < max_mass:
        raise ValueError("The requested bin edges do not cover the full mass range.")

    if ax is None:
        _, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    # I chose counts because the number of measured events in each bin is
    # useful when assessing sparse parts of the distribution.
    ax.hist(masses, bins=edges, color="#246a83", edgecolor="white")
    ax.set(
        title=f"Detected particle masses ({len(masses)} events)",
        xlabel="Fitted mass (kDa)",
        ylabel=f"Events per {bin_width_kda:g} kDa bin",
    )
    return ax


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--output", type=Path, help="Save the plot to this file.")
    parser.add_argument(
        "--detail",
        nargs=2,
        type=float,
        metavar=("LOW", "HIGH"),
        help="Add a detail panel for this mass range in kDa.",
    )
    args = parser.parse_args()
    if args.detail:
        low, high = args.detail
        if not (math.isfinite(low) and math.isfinite(high) and low < high):
            parser.error("--detail requires finite bounds in increasing order")
        figure, (overview, detail) = plt.subplots(
            2, 1, sharey=True, figsize=(9, 7), layout="constrained"
        )
        masses = _read_masses(args.csv_path)
        _draw_mass_histogram(masses, 25, overview)
        # I chose to keep the same bins and count scale because the detail
        # panel should show the same distribution over a narrower range.
        _draw_mass_histogram(masses, 25, detail)
        detail.set(title=f"Detail from {low:g} to {high:g} kDa", xlim=(low, high))
    else:
        figure = plot_mass_histogram(args.csv_path).figure
    if args.output:
        figure.savefig(args.output, dpi=150)
    else:
        plt.show()
