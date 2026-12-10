# Mass distribution

Run with Python 3.12 after installing NumPy and Matplotlib.

```sh
python -m pip install numpy matplotlib
python mass_histogram.py eventsFitted.csv --detail 0 600 --output mass_histogram.png
python -m unittest -v
```

![Full fitted mass distribution and detail from 0 to 600 kDa](mass_histogram.png)

The detail panel uses the same 25 kDa bins and count scale as the overview. It makes the low-mass groups easier to see while the overview shows the negative fits and the high-mass tail. I used 25 kDa bins because they separate the two main low-mass groups while keeping more events per bin than the 15 kDa view.

Most of the detected events fall between 50 and 175 kDa. The two busiest ranges are 50–100 kDa (119 events) and 125–175 kDa (83 events). Together they account for about 61% of the 330 fitted masses. Five rows had no fitted mass and were left out. The mass ranges include the lower bound and exclude the upper bound.

There is also a broader group at 425–550 kDa (62 events) and a smaller group at 925–1,100 kDa (14 events). I checked 15, 25 and 50 kDa bins with edges aligned to zero. The low-mass concentration and the group around 500 kDa remain visible at all three widths. The two low-mass peaks are distinct at 15 and 25 kDa, but 50 kDa bins smooth over the dip between them. The events around 1,000 kDa are sparse enough that I would avoid assigning an exact peak mass.

The distribution suggests several mass populations. The group around 1,000 kDa is roughly twice the mass of the group around 500 kDa, so a dimer is one possibility. I'd check whether the groups recur in an independent measurement with the same calibration. If the smaller group is a reversibly associated dimer, a dilution series could help test the idea by showing whether its relative abundance falls as the sample is diluted. An independent measurement of molecular mass could help distinguish a dimer from an unrelated species of similar mass. Differences in detection or fitting can affect how well the counts reflect the sample composition.

The plot includes 18 negative fitted masses. Those values are physically implausible, so I'd check the measurement background and the quality of those fits before interpreting them. There are only three events above 1,800 kDa, too few to confidently call them a separate population.

# RecentHistoryBuffer review

I would request changes before merging. Fixed-capacity NumPy storage and modulo indexing keep memory use bounded and make individual writes inexpensive. The integer and slice overloads also make the intended return types clear.

- **Fix logical indexing before merging.** With a capacity of three, write values 10, 11, 12 and 13 at indices 0 through 3. Reading `history[0]` returns 13 even though index 0 has expired. Reading `history[2:3]` returns an empty array even though 12 is still retained. In the laser-power example, an empty slice makes the recent mean `NaN`, so the falling-power check never triggers for that window. Reject expired indices explicitly and return retained values in chronological order across the wrap. In this example, `history[2:4]` should return `[12, 13]`, since the slice stop is exclusive.
- **Define which writes and reads are valid.** Index zero appears written before the first write, and gaps or out-of-order writes make the latest index insufficient to establish which slots are valid. Document and enforce sequential writes, or track the logical index stored in each slot. Define how omitted bounds and negative steps should behave. Use explicit exceptions for invalid reads because optimized Python can remove assertions.
- **A failed write advances the latest index.** The buffer updates the index before assigning the value. With the capacity-three example above, writing a string at index 8 in the float buffer raises `ValueError`, but reading index 8 then returns the old value 12. I'd update the latest index only after the assignment succeeds so a rejected write leaves the buffer state intact.
- **Writing to an expired index overwrites a current reading.** After writing values 10 through 13 at indices 0 through 3 in a capacity-three buffer, writing −99 at index 0 makes a read of index 3 return −99. Both indices map to the same slot. I'd reject writes to expired indices before changing storage. If the API only needs sequential writes, I'd enforce that rule explicitly.
- **Startup affects both reductions.** Default initialization fills the buffer with NaN, and `np.min` and `np.max` propagate it. The laser threshold comparison can therefore silently evaluate to false while the buffer is warming up. Decide whether reductions use recorded values only, and define the result for an empty buffer and for a genuinely recorded NaN. Also validate positive capacity and make the default fill compatible with the chosen dtype or reject incompatible combinations explicitly.
- **Length and array access need clearer contracts.** `__len__` is missing its return statement. Specify whether length means capacity or the number of recorded values. Rename `getArr()` to follow Python naming conventions and decide whether callers should have a copy, a read-only view, or deliberate mutable access. The current return value lets callers bypass the class's indexing rules. Correct the copy-pasted `max()` comment.
- **Define thread ownership.** The example has a producer and a reader. Updating the latest index before assigning the value can expose incomplete state, and reductions or slices can race with writes. If cross-thread use is supported, synchronize the write and snapshot operations. Otherwise document the need for external synchronization.

The overwrite test starts with a minimum of −2. After writing 8 into the same slot, the minimum must rise to 4. That checks that the old minimum is evicted and that the reduction still includes the other retained slots. The ordinary, overwrite and single-slot tests protect the behaviour a recent-history buffer should preserve. The startup NaN, recorded NaN, zero-capacity and default integer-fill tests document current behaviour so those expectations can change deliberately once the API contract is agreed.

## What I'd change in production

I'd reject zero capacity when creating the buffer so a configuration error fails at startup. I'd give the alert an explicit state for missing readings so a NaN can't silently suppress a warning. If a producer and an alert reader share the buffer, I'd have the reader take a consistent snapshot before calculating a minimum or mean.

For the histogram, I'd log the source file and row number for any rejected values if the import is allowed to continue. When comparing runs, I'd use the same bin edges so each bar covers the same mass range.
