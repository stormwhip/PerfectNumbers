# RETRACTION — (11,16) first-fiber closures `f = 52, 60` (v1 → v2)

**Status: the v1 claim that the first exponents `f = 52` and `f = 60` are
closed is RETRACTED.** `f = 52` and `f = 60` are **NOT closed**; they are back
in the residual list. The corrected scope is **29/47 first fibers covered and
18 residual** (the 25 accepted forests + the 4 nested packets 10, 13, 25, 26).
The key `(11,16)` and shard `P11_I00005` remain OPEN.

## What was wrong

The v1 report applied the ported weight-two `t`-price in its **fixed-Euler**
form:
`N >= 11^16 · t^f · t^(2(f-1)) / F`, and used it to exclude the whole first
fiber at `f = 52` (floor 2588) and `f = 60` (floor 2989).

But for even `f` the Euler prime `q` is **external** to the prefix (`q ≠ 11`,
`q ≠ t`), and `i = v_t(q+1)` can be nonzero. The fixed-Euler form implicitly
charges the Euler row as if `i = 0`.

## Corrected inequality (independent audit)

With `d = f-1`, `Q(i) = max(5, 2·t^i - 1)` (valid because the Euler prime is
`1 mod 4` and `=-1 mod t^i` when `i >= 1`), Euler exponent `alpha = 1 mod 4`,
and `i = 0..d`:

```
alpha = 1 :  N >= 11^16 · t^f · Q(i)   · t^(2(d-i)) / F
alpha >= 5:  N >= 11^16 · t^f · Q(i)^5 · t^(2(d-i)) / F
```

(the Euler row supplies `e = v_t(sigma(q^alpha)) = i` because `alpha <= 3433`
and `(alpha+1)/2 < t`, so the atom supply is `d - i`; `F` is the conservative
weight-two loss factor, unchanged `= 256.../211... ≈ 1.21`).

Exact integer results (recomputed by `verify11x16.py` v2):

| f | d | `alpha = 1` closed | `alpha = 1` OPEN | `alpha >= 5` |
|---:|---:|---|---|---|
| 52 | 51 | `i <= 11` | **`i in [12,51]` — OPEN** | all `i = 0..51` excluded |
| 60 | 59 | `i <= 35` | **`i in [36,59]` — OPEN** | all `i = 0..59` excluded |

The v1 floors 2588 / 2989 are exactly the `i = 0` (`Q(0) = 5`) slices of the
`alpha = 1` bound and therefore do **not** prove closure.

## Corrected status and artefacts

* `certificate_11x16.json` is now schema
  `overnight11-16/partial-first-fiber/v2`:
  `price_closed = []`, a `price_retraction` record, and a `price_ibranch`
  section with the exact closed/open `i` sets for `f = 52, 60`;
  `residual_18` includes 52 and 60; the old `residual_16` is kept only as
  `residual_16_retracted` for the historical record.
* `verify11x16.py` (v2) re-derives the external-Euler `i`-branch from scratch
  and **no longer claims any full-fiber closure at 52/60**; it verifies only
  the subcase exclusions above. It exits 0 with 15,803 machine checks.
* `tamper11x16.py` now rejects 11 mutations, including mutations of the
  i-branch closed/open lists and the retraction record.
* `REPORT.md` §0, §2 (A4b), §4, §5 and the honesty notes are updated to the
  corrected 29/47-covered, 18-residual status.

No new closure is claimed anywhere in this directory. The four nested closures
(10, 13, 25, 26) and the 25 accepted forests are unchanged.
