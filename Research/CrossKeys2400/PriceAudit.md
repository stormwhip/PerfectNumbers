# Correction: Euler valuation is not generally `v_t(e+1)`

The older `Overnight1116` corrected-v2 proof restricts the extra Euler supply to `i=v_t(e+1)` even when the Euler exponent `α≥5`. This is incomplete: orders other than two can divide `α+1` and contribute. The previous short handoff for `(11,16)` `f52`, `f60` reused this step. The repair below no longer uses it. When `α=1` the step is valid, since the only possible positive-supply order is two; order one contributes nothing because `2<t`.

## Repaired all-order argument

Let `t=50544702849929377`; `σ(11^16)=t`, `t∤σ(t^f)`. The residual demand is `d=f−1`. For any additional prime-power atom `r^a`, the bound `3^5099>10^2400` gives `a+1≤5099<t`. If `r≡1 (mod t)`, there is no t-supply. Otherwise positive supply requires `o=ord_t(r)>1`, `o|a+1`; its exact contribution is `b=v_t(r^o−1)` by LTE, since `t∤(a+1)/o`. For an ordinary exponent `a` even this forces odd `o` and `a≥o−1`. For the Euler exponent `a≡1 mod4` with `a≥5`, only orders `o|t−1`, `v_2(o)≤1` can contribute, and `a` is at least the smallest `a≥5, a≡1 mod4, o|a+1`. These tests enumerate all possibilities, including odd Euler orders and even orders larger than two.

For a candidate atom to cost less than `t^(2b)`, its base must lie below `t^b`: the least admissible exponent is at least two and the inequality is strict. For each order and each depth `b`, it suffices to scan the least positive lifts of the primitive `o`th roots modulo `t^b`. The factorization of `t−1`, primitive generator, simple-root Hensel arithmetic, exponent bounds, and strict integer cutoff are all checked. A Fermat filter is used only to discard composites; it never discards a prime. Monotone pruning discards a residue above the largest possible cap because all of its lifts have at least that least-residue value.

The [fast isolated receipt](ReplayEulerRepair.json) finds **no deficit** in either ordinary or Euler atoms, with 543 and 461 surviving lift checks respectively. An unpruned execution of the same recurrence tested 319,780 and 271,459 points with equal loss products. Therefore the product of all positive-supply atom powers is at least `t^(2d)`. Disjoint from the fixed primes, this certifies `N≥11^16 t^f t^(2d)>10^2400`; decimal floors are **2589** for `f52` and **2989** for `f60` throughout `α≥5`.

When `α=1`, set `i=v_t(e+1)`. The same ordinary scan independently proves `11^16 t^f·max(5,2t^i−1)·t^(2(d−i))>10^2400` for `i≤11` (`f52`) and `i≤35` (`f60`), minimum floor 2405 in both. For the rest, the previously published [f52 integer forest](Fiber52x11x16.json.gz) and f60 quotient obstruction remain applicable exactly as written for `α=1`. The f52 kernel now independently reconstructs its ordinary loss instead of borrowing the historical value. Thus neither full-fiber proof relies on the old v2 Euler claim. Other cross-key packets have no dependence on this correction.

## Cold replay

```text
python -I -S -B Research/CrossKeys2400/RepairEuler.py --repo .
python -I -S -B Research/CrossKeys2400/Full52.py --repo . --packet Research/CrossKeys2400/Fiber52x11x16.json.gz
python -I -S -B Research/CrossKeys2400/Verify.py --repo . Research/CrossKeys2400/FiberPacket11x16.json.gz
```
