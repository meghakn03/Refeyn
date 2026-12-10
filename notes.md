# Mass distribution

Run with Python 3.12 after installing NumPy and Matplotlib.

```sh
python -m pip install numpy matplotlib
python mass_histogram.py eventsFitted.csv --output mass_histogram.png
python -m unittest -v
```

![Histogram of fitted particle masses in 25 kDa bins](mass_histogram.png)

Most of the detected events fall between 50 and 175 kDa. The two busiest ranges are 50–100 kDa (119 events) and 125–175 kDa (83 events). Together they account for about 61% of the 330 fitted masses. Five rows had no fitted mass and were left out. The mass ranges include the lower bound and exclude the upper bound.

There is also a broader group at 425–550 kDa (62 events) and a smaller group at 925–1,100 kDa (14 events). The histogram suggests the sample contains several populations. The group near 1,000 kDa is roughly twice the mass of the group near 500 kDa, so a dimer is one possibility. We'd need more evidence to tell whether those groups are related or to identify the particles. The counts show what was detected, and differences in detection or fitting could affect how well they reflect the composition of the sample.

The plot includes 18 negative fitted masses. Those values are physically implausible, so I'd check the measurement background and the quality of those fits before interpreting them. There are only three events above 1,800 kDa, too few to confidently call them a separate population.

# RecentHistoryBuffer review

I would request changes before merging. Fixed-capacity NumPy storage and modulo indexing keep memory use bounded and make individual writes inexpensive. The integer and slice overloads also make the intended return types clear.

- **Slices lose data across the wrap.** Applying modulo to each endpoint turns a chronological range into a single physical slice. At capacity 50, `[45:55]` becomes `[45:5]` and returns an empty array. A full-capacity range can also map to identical endpoints. Map the requested logical indices to slots in order, or join the two physical segments for a unit-step slice. Treat the stop as exclusive, so a slice can include the newest item by stopping at one past its index. Define how omitted bounds and negative steps should behave.
- **Reads can silently return a different measurement.** A logical key older than the retained window can pass the upper-bound check and return whatever later write reused that slot. Index zero appears written before the first write, and gaps or out-of-order writes make the latest index insufficient to establish slot ownership. Document and enforce sequential writes, or track the logical index stored in each slot. Use explicit exceptions for invalid reads because optimized Python can remove assertions.
- **Startup affects both reductions.** Default initialization fills the buffer with NaN, and `np.min` and `np.max` propagate it. The laser threshold comparison can therefore silently evaluate to false while the buffer is warming up. Decide whether reductions use recorded values only, and define the result for an empty buffer and for a genuinely recorded NaN. Also validate positive capacity and make the default fill compatible with the chosen dtype or reject incompatible combinations explicitly.
- **Length and array access need clearer contracts.** `__len__` is missing its return statement. Specify whether length means capacity or the number of recorded values. Rename `getArr()` to follow Python naming conventions and decide whether callers should have a copy, a read-only view, or deliberate mutable access. The current return value lets callers bypass the class's indexing rules. Correct the copy-pasted `max()` comment.
- **Define thread ownership.** The example has a producer and a reader. Updating the latest index before assigning the value can expose incomplete state, and reductions or slices can race with writes. If cross-thread use is supported, synchronize the write and snapshot operations. Otherwise document the need for external synchronization.

The worked tests cover a fully written buffer, eviction of the previous minimum, explicit fill, and the current default NaN behaviour. The last case documents the existing startup behaviour so it can be revised with the contract.
