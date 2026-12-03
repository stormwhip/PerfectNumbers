# Complete pure-output band above the analytic cofactor cap

Under precisely the [small exterior zero-return emitter origin hypotheses](Proof.md), the [exact cofactor proof](Cofactor.md) shows purity for `q>P₀=50146455740326778648860674`. The new [cold checker](PureAnalytic.py) excludes `P₀+1≤q<8·10^25`, disjoint from the [previous pure-output extension](PureExtension.md) and [top band](PureTail.md). Together these imply **`q≤50146455740326778648860674` in the named subcase only**. There is no claim about other emitter types or the whole Euler origin.

Upper-end trimming of the monotone geometric windows leaves six windows with 331,184 raw integer bases before prime, size, and scope filters. The rebuilt exact candidate pool has 10,534 rows: 9,667 fail by explicit strong compositeness witnesses, and all 867 remaining rows fail exact disjoint net pricing, without requiring their Euler candidates to be prime. Of these, 849 have a certified large forced exterior satellite and 18 have completely factored small Euler output. The latter are charged only after dropping the whole small leave-one-out premium, using the same inequalities as the earlier bands.

One smooth row forces the small owner 6287, whose ordinary net minimum is **below one**. Its actual minimum is taken over all even exponents meeting the forced multiplicity and the global size ceiling, checking banned output and exact fixed-prime returns; the checker uses this fractional refund rather than the positive-only shortcut. The same exact enumerator handles all small satellite owners; large satellite owners use the established exact net helper.

The [ledger](PureAnalyticLedger.json) is pinned after LF normalization by SHA-256 `498cb4543c3f53ecc35e2b7cf9b21410a3be497cc3b7402434ed32ddf1b15f26`. The cold run independently recomputes the analytic cofactor cap, regenerates the full candidate set, and proves each large satellite prime via deterministic 64-bit primality or recursive Pocklington.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/PureAnalytic.py
```
