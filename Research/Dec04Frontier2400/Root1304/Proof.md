# Canonical (13,4): whole first fibers at 30941

**The canonical key and its [singleton shard](../../../StudyDec02/OpenFrontier.json#L176-L181) remain open.** For `v₁₃(N)=4`, the exact row forces prime `q=σ(13⁴)=30941`; the canonical order forbids `19,7,11,31`. All new proofs use exactly those four forbiddens and only the two exact rows `(13,4),(30941,f)`. No extra support/Euler hypothesis is added.

The [replay](Replay.py) independently compares exact integer arithmetic with stock Compose (Euler parity, banned emission, fixed-row oversupply, partial abundancy, and complete forced-divisor size). It checks 122 arithmetic-live first values and a strict raw size tail at `f=534`. Equality is retained. No surviving value is claimed to occur in an odd perfect number.

## Frozen history and non-overlap

* [Original integer forests](../../AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json): 28; [CrossKeys](../../CrossKeys2400/ReplayLarge.json): 11 disjoint new, giving 39.
* [UnifiedEvening net](../../UnifiedEvening2400/Matrix/EulerOdd/Net.json#L114-L145): 16 even, of which five overlap `{186,196,226,228,240}`; nine odd, of which `185` overlaps. Thus **19 additional**, not 25.
* The [forced-row surplus](../../UnifiedEvening2400/Matrix/EulerOdd/SurplusAudit.py), [Child105](../../UnifiedEvening2400/Matrix/EulerOdd/Child105.py) and [V22 residual Euler](../../ProofTreeV22/Fiber172.py) separately exclude `101,105,172`. The two UnifiedEvening supplements are not in its net JSON.

This leaves **61 historically excluded and exactly 61 in the frozen complement**. The inputs are SHA-256 pinned with LF-normalized text; the [receipt](Receipt.jsonl) publishes the full original domain, historical union, pinned complement, new exclusions, and final residual. Initial exploratory re-discoveries of `101` and `105` were never promoted or credited. A separate cold run passed the original forest packet, NetDelta, EulerOdd Check, SurplusAudit, Child105, and Fiber172. The CrossKeys arithmetic rerun was stopped before completion; its published receipt and raw certificate are pinned, and its fibers are counted only as inherited coverage.

## New whole fibers

Stock V22 excludes **five** new whole first fibers, `81,93,122,140,158` (49 checked terminal leaves). The [independent two-pivot proof](F168/SecondPivot/Proof.md) also closes first valuation 168, using the 29-digit pivot's direct and stock exclusions and all seven compatible rows of its last child. The [f166 composition](NextEven/FinalResidual/Proof.md) excludes one more whole first fiber, using 21 strictly priced size forests and exact prime certificates. The [f162 composition](F162/Trailing10/Proof.md) closes the last exact second value by a four-root ownership forest. The [f138 split](F138/Proof.md) excludes all four children using independently checked ownership forests. For `f136`, [the first exact split](F136/Proof.md) rules out three high pivot valuations, and [the Euler singleton at pivot valuation 10](F136/Trailing10/Proof.md) is strictly overabundant. The [valuation-12 forest](F136/Trailing12/Proof.md) closes with a strict floor of 2418. The [last valuation-6 forest](F136/Trailing6/Proof.md) closes with a strict floor of 2406, completing the first fiber. The covered total is **71 of 122**, leaving **51**; the key and its shard remain open. Four trees use the cyclotomic quota rule; the `f=140` tree uses cyclotomic return and rebate checks. Both producer hints and probable-prime tests are discovery only. The stock V22 verifier authenticates all 64-bit primes and any [offline ECPP chains](Registry.json) used in the exact-tree replay. The [focused trials](FocusedTrials.json) record selected unsuccessful runs; an unfinished tree is not a certificate.

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1304/Replay.py
```
