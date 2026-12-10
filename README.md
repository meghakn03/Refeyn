# Particle mass analysis and buffer review

Use Python 3.12. From the project folder, create a virtual environment and install the dependencies.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Generate the histogram

Place your local copy of `eventsFitted.csv` in the project folder. The input CSV needs a `masses_kDa` column. The supplied CSV and assessment PDF are kept outside Git.

```sh
python mass_histogram.py eventsFitted.csv --detail 0 600 --output mass_histogram.png
```

The [saved histogram](mass_histogram.png) shows the full distribution and a closer view from 0 to 600 kDa. See [notes.md](notes.md) for the sample interpretation and the review of `RecentHistoryBuffer`.

## Run the tests

```sh
python -m unittest -v
```

The tests run without the supplied CSV or PDF.

## Verification

All 16 tests passed from a fresh local checkout using Python 3.12.14. After adding the supplied CSV, the command above regenerated a histogram that matched the committed PNG byte for byte.

### Local stress test

- The histogram put all 495,000 valid masses from a 500,000-row synthetic CSV into the expected bins and skipped 5,000 blank rows. Plotting and rendering took 1.10 seconds.
- The plot accepted 10,000 bins and rejected 10,001 before drawing.
- Across 1 million sequential buffer writes at capacities of 1, 50, and 1,024, all 7,869 sampled minimum and maximum comparisons matched a reference `deque`. The buffer check covered sequential writes and reductions.

The combined run peaked at 212 MiB of resident memory.
