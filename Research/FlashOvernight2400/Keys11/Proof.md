# Root-11 exact keys — proof packet

Target: odd perfect `N`, `σ(N)=2N`, `N>10^2400`; canonical root order `(19,7,11,31,13,3,5,17)`.
Frozen base `4793cb5a`; branch `research/flash-overnight-2400`. Write scope
`Research/FlashOvernight2400/Keys11/`; no other directory touched, no commit.

## 0. Result

| key | status | first-value domain | excluded | residual |
|---|---|---:|---:|---:|
| `(11,48)` | `INCOMPLETE_FRONTIER` (one first value) | 19 | **18** | `{12}` |
| `(11,16)` | `INCOMPLETE_FRONTIER` | 47 | 29 | 18 values |
| `(11,18)` | `INCOMPLETE_FRONTIER` | 37 | 16 | 21 values |
| `(11,4)` | `INCOMPLETE_FRONTIER` | 211 | 42 | 169 values |
| `(11,6)` | `INCOMPLETE_FRONTIER` | 98 | 21 | 77 values |

**New in this packet.** At `(11,48)` the two previously open first fibres `v_t=12,16` were
split at their forced second pivots and their complete second-layer domains enumerated
(43 + 76 = **119 exact `h`-cells**). All 76 cells of `v_t=16` are now excluded, so the whole
first fibre `v_t=16` is closed — the key moves from 17/19 to **18/19 excluded first values**.
The `v_t=12` fibre is narrowed from 15 open cells to **3** open cells (`h = 2,4,6`).
Current cell ledger: **32 forest cell certificates + 84 auxiliary-bound cells + 3 open cells**.
The shard `P11_I00002` is shared with `(11,6)`, so even a completed `(11,48)` would not close
a shard; the key itself is the claimed product.

## 1. Exact first-pivot domain (all five keys)

`A=σ(11^e)` is completely factored and every factor is proved prime (deterministic <2^64
Miller–Rabin; exact Pocklington records for `t=100641220283951395639601683`). For
`c=v_q(A)`, the forced first exponent `f` runs from `c` while `11^e(A/q^c)q^f ≤ 10^2400`,
keeping only states satisfying the frozen rule (bans, at most one odd/Euler exponent with
`≡1 mod 4` and `q%4=1`, `σ`-abundancy at most 2, forbidden support, exact size tail).
Rebuilt independently by `Verify11.py` `domain()`:

| key | pivot `t` | live `v_t` values | strict tail |
|---|---:|---:|---:|
| `(11,4)` | 3221 | 211 | 683 |
| `(11,6)` | 45319 | 98 | 514 |
| `(11,16)` | 50544702849929377 | 47 | 143 |
| `(11,18)` | 6115909044841454629 | 37 | 127 |
| `(11,48)` | 100641220283951395639601683 | 19 | 90 |

## 2. `(11,48)` — forced second pivots

`t=σ(11^48)=43·45319·510810301·1065264019·100641220283951395639601683`, `v_t(σ(11^48))=1`.
The genuinely open first values were `v_t=12` and `v_t=16` (the other 17 are covered by frozen
packets listed in §5). For each, a certified prime divisor of `D` is a **compulsory** prime of
`N`:

* `v_t=12`: `r=7069630231`, exactly `v_r(D)=1`, `r|σ(t^12)`, `r ∤ X`;
* `v_t=16`: `r=20639`, exactly `v_r(D)=1`, `r|σ(t^16)`, `r ∤ X`.

If `r^h` is the exact component (`h=v_r(N)`), the complete `h`-domain is re-derived from
`lcm(X,S)` with the strict monotone size tail; it is finite and fixed:
`v_t=12`: 43 values `2..86` (tail 174); `v_t=16`: 76 values (tail 348). Every completion with
`v_t=f` has exactly one of these `h`, so covering all cells closes the fibre.

## 3. Per-cell certificates (frozen-core arithmetic)

For a cell `[(11,48),(t,f),(r,h)]` the certificate is a validated outgoing forest
`(roots, owners, head)` re-rooted from the frozen Slim donor forests; validation requires
every node prime (ECPP chain or Pocklington record bound to the exact subject), acyclic
one-parent ownership, roots dividing the forced remainder `D`. Two independent integer
recurrences are recomputed for every accepted cell:

1. the branch-aware `Compose.Forest` recurrence (one Euler coupon, monotone prime-power tail);
2. the direct `exact_leaf` recurrence of the frozen `PivotCheck.py`.

Both must be strictly `> 10^2400` (floors recorded in `certs/cell48_*.json`). If an edge is
not active at the chosen exponent it is simply not charged; activation is recomputed from
the actual integer `σ` value, never assumed from the donor packet.

Growth (discovery only, outside acceptance) was by witness-guided addition of donor-pool
children and factorisations of stripped `σ` remainders; every added node is certified before
acceptance.

## 4. Auxiliary bound for the remaining `h`-cells

For `h` not covered by a cell forest the two-row graft `G` of `[(11,48),(t,f)]` gives the
necessary lower bound

```
N  ≥  ( r^h · nonsupport(σ(r^h), U) ) · v1,        U = X·D·∏owners
```

where `v1` is the frozen outgoing-forest bound of `G` with the Euler prime placed among the
other roots (or external), and the `r`-row's exact charge is the standard exact-component
accounting used by all `(11,48)` packets (`Price48.md`, `Heads1148.json`). Each of the 84
auxiliary cells satisfies this strictly `>10^2400`; the floors are recomputed by
`Verify11.py` from `certs/aux48_*.json` (v1 floors 1983/2196 for `f=12`/`16`; `f=4`: 1595).
The `f=4` fibre additionally uses the frozen `Cert1148` replay (`h=4,6`) plus this auxiliary
bound (`h=10,12`).

## 5. First-value coverage of `(11,48)` (18/19)

| first values | evidence | verifier |
|---|---|---|
| 38, 40, 42, 44 | frozen `Forests.json.gz` leaves | replayed by `Verify11.py` |
| 14, 24, 26, 32 | `Second-11-48-*.json.gz` nested splits | frozen `SecondTree.py --verify` |
| 2, 8, 10, 18, 22, 28, 30 | `Slim/F*.json.gz` forests | frozen `Eleven48.py` |
| 4 | `Cert1148` (h=4,6) + auxiliary (h=10,12) | frozen verifier + `Verify11.py` |
| 36 | `Price48Depth.json.gz` valuation/lattice certificate | frozen `PivotPrice48Depth.py` |
| **16** | **76/76 second-layer cells (new)** | `Verify11.py` |
| **12** | 40/43 cells; **open `h=2,4,6`** | `Verify11.py` |

Residual cells (exact, with current twin-recurrence floors): `h=2` (10^2240), `h=4`
(10^2392), `h=6` (10^2315); the `v_t=12` fibre is therefore not closed. The other four keys
keep their frozen residual sets (18 / 21 / 169 / 77 first values).

## 6. Reproduction (offline; frozen files read-only)

```
python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys11/Verify11.py
```

The verifier: checks SHA-256 of every frozen input; rebuilds the five exact domains;
replays all 107 frozen first-fibre leaf forests with both recurrences; rebuilds the exact
`h`-domains of `f=12,16,4`; re-verifies every cell certificate in parallel shards; replays
the 84+2 auxiliary bounds; executes the frozen third-party verifiers for the inherited
packets (`SecondTree.py --verify`, `Cert1148.py`, `Eleven48.py`, `PivotPrice48Depth.py`) as
offline subprocesses; recomputes the exact residuals and compares them with `Residual.json`.
Non-zero exit on any failure. `certs/` holds the forest and ECPP data; `Residual.json` and
`Summary.json` are the machine-readable ledgers; `Progress.md` is the work log.
