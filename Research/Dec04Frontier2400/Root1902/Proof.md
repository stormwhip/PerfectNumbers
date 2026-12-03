# Twelve complete first fibers in (19,2)

Since `σ(19²)=3·127`, the first pivot chosen here is 127. [Replay](Run.py) uses Euler parity, exact `σ`, divisibility after removing the single even factor when present, fixed valuations, and monotone `3·19²·127^f>10^2400` starting at `f=1140`. It regenerates **284** arithmetic-live possibilities for `v₁₂₇(N)`. The arithmetic test is necessary, not sufficient.

The [receipt](Receipt.json) records **12** whole first fibers closed by cold V22 verification, leaving **272** on this axis: `524, 530, 536, 548, 550, 554, 558, 560, 562, 564, 566, 568` are the excluded ones. The first four-second high-end discovery batch had six complete certificates on its 40 largest values. A targeted follow-up with hints from known factors produced six more on six chosen near-closing values; the replay uses no hints and accepts only fully closed trees. A separate three-second control on the 32 smallest values, `2,4,…,64`, left all 32 open. These discovery selections are not a general success-rate benchmark or a whole-key/shard change.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1902/Run.py
```
