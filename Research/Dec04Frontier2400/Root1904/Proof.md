# Canonical (19,4): whole first fibers at 911 and 151

**The key remains open, and no shard closure is claimed.** The [frozen frontier](../../../StudyDec02/OpenFrontier.json#L77-L79) indexes this key in `P19_I00001`. The [Flash ranking](../../FlashOvernight2400/Batch/Ranking.md#L47) lists the bare prefix with `A=151·911`. The [historical SupportSplit packet](../../SupportSplit/Readme.md#L19-L24) excludes a conditional complete small-prime support mask, not a whole first valuation at either pivot. A bounded key/path search found no earlier whole-fiber proof at these axes. The historical verifier replayed with `new_actuals=[]` after reading the LF-normalized pinned Git blob; the Windows worktree CRLF bytes fail the old raw hash. No historical support mask or bound is scored here.

For the canonical exact prefix `v₁₉(N)=4`, `σ(19⁴)=137561=151·911` divides `N`. Both factors are prime, both `3 mod 4`, and both compelled to positive even valuation by Euler's form. At axis `q`, the exact raw size floor `19⁴·(137561/q)·q^f` strictly exceeds `10^2400` for the first time at `f=809` (`q=911`) or `1098` (`q=151`). The [replay](Replay.py) separately checks independent integer arithmetic and stock Compose at every earlier value, keeping equality. The arithmetic-live sets are exactly even `2..404` (202) and even `2..548` (274), respectively. Survival means not ruled out by this enumeration, not existence.

## Modal preprocessing

For each listed small prime `p`, the replay checks the identity `p | σ(q^f)` iff `f+1` is a multiple of `ordₚ(q)`, or of `p` when the order is one. At `q=151` the `f+1≡0 mod 15` family compels `3,5,7`: the orders at `3,5` are one, and at `7` the order is three. Even allowing the most favorable `5^1` Euler minimum, the exact abundancy product on `19⁴·151²·911²·3²·5·7²` exceeds 2. This independently rules out all 18 heights `f≡14 mod 30` in this domain. Each also has a stock certificate and is counted **once**. The analogous tested small-prime moduli at `911` did not yield an unconditional abundance family.

## Whole-fiber coverage

The [cold receipt](Receipt.jsonl) gives exact closed and open heights on each axis: `q=911` excludes **29 of 202** (173 open); `q=151` excludes **52 of 274** (222 open), including 36 of the upper 40. The four upper-band gaps at `q=151` are `478,486,498,508`. See [focused trials](FocusedTrials.json) for unfinished retries. V22 verifies every tree against only `bound 2400`, exact `19 4`, and exact `q f`; donor hints and unverified discoveries are never accepted. The two axes partition the **same key** differently, so the counts are not additive. Initial producer trials covered the upper 40 live heights per axis and the 18-height modal family at 151 (two overlap that upper band); donor retries followed within those bands. No incomplete tree or conditional historical support exclusion is claimed as whole-fiber credit.

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1904/Replay.py
```
