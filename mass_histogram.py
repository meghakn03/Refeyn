"""Plot the particle masses exported by DiscoverMP."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes


def plot_mass_histogram(
    csv_path: str | Path, *, bin_width_kda: float = 25, ax: Axes | None = None
) -> Axes:
    """Plot counts per mass bin and return the axes for saving or annotation."""
    if not math.isfinite(bin_width_kda) or bin_width_kda <= 0:
        raise ValueError("Bin width must be finite and positive.")

    masses = []
    with open(csv_path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if "masses_kDa" not in (reader.fieldnames or []):
            raise ValueError("The CSV must contain a masses_kDa column.")
        for row in reader:
            raw_mass = (row["masses_kDa"] or "").strip()
            if not raw_mass:
                continue
            try:
                mass = float(raw_mass)
            except ValueError as error:
                raise ValueError(f"Invalid mass on CSV line {reader.line_num}.") from error
            if not math.isfinite(mass):
                raise ValueError(f"Non-finite mass on CSV line {reader.line_num}.")
            masses.append(mass)

    if not masses:
        raise ValueError("The CSV contains no particle masses.")

    # Align the edges to multiples of the bin width so zero is a bin boundary.
    first = math.floor(min(masses) / bin_width_kda)
    last = math.floor(max(masses) / bin_width_kda) + 1
    edges = [index * bin_width_kda for index in range(first, last + 1)]

    if ax is None:
        _, ax = plt.subplots(figsize=(10, 5), layout="constrained")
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
    args = parser.parse_args()
    axes = plot_mass_histogram(args.csv_path)
    if args.output:
        axes.figure.savefig(args.output, dpi=150)
    else:
        plt.show()
