# Completing the previously skipped near fifth-Euler residue

**Result:** all **960** remaining exact pairs in the frozen omitted-band ledger are excluded, including `q=7077449` and all seven higher-actual-return bases. Combined with the predecessor receipts, all **17,372** qualified near pairs in the old missed `q≡2 (mod 3)` class are now excluded: `4 + 16,408 + 960`. This is a statement about fixed Euler component `q^5`; it does not close `(31,268)`, extend to all Euler exponent five, change any shard count, or affect linear-Euler grids.

## Scope and comparator

Use the same fixed state and exact near census as the [predecessor](../../Dec04Frontier2400/Readme.md#L32-L36): `31^268∥N`, `3229^102∥N`, `N≤10^2400`, `7,11,19∤N`, odd Euler component `q^5` with `1000<q≤10^7`, `q≡2 mod 3`, `gcd(q+1,31·3229)=1`. The exterior premise `gcd(q,XD)=1` is rechecked for the complete qualified census, not inferred purely from the origin condition. The actual return coordinates come from `σ(q^5)=(q+1)(q²+q+1)(q²−q+1)`; they can be nonzero. The checker pins all earlier receipts and subtracts the exact predecessor union, including the four V22 witnesses, before checking equality of the proved base set to the complete 960-member residual.

Our starting size comparator is the published **39/20 improved loss bank with 1/8 internal reserve already applied**, not raw forest mass. The improvement here is complete direct factor discovery on the three small factors of `σ(q^5)` (at most 47 bits in this band), then finite ownership splits only where the direct test fails. The previous discovery [used `factorint(limit=3000)`](../../Dec04Frontier2400/DiscoverNearOrigin31.py#L25-L34) and discarded uncertified residual composites. Exact full factors, not an abundance estimate or a new dual multiplier, close 944 residues directly. All 16 others close with short finite-head forest witnesses. Neither the optional Hensel envelope nor the parity dual from the parent packet is used to claim these exclusions.

## Net-price accounting and tail verification

Write `X=31^268·3229^102`, `D=(σ(31^268)/3229)·σ(3229^102)`, `Y=31^268·3229^101`, and `m=31^i·3229^j` for the **actual** Euler return. For each named ordinary exterior row `r^h`, price only the exact net factor

\[
 W(r,h)=\frac{r^{20h}}{(31^{v_{31}(\sigma(r^h))}3229^{v_{3229}(\sigma(r^h))})^{39}}.
\]

Each named base is certified prime, different from the fixed bases and Euler, coprime to `D`, and not any of the two rebate owners or their two refund children. Every named base actually divides the indicated parent output. Its exact source valuation is rounded up to an even exponent lower bound (the Euler slot is already occupied). Every root and descendant is globally distinct even across mutually exclusive branches. The uncharged ordinary subset therefore still admits the same improved bank: no rebate dependency is removed, and the residual two-target flow is at most the original capacity. A named base's full mass and two target returns are included once as its net factor. A child is charged only on the head branch whose parent output actually forces it. Other unnamed output has *not* been booked as anonymous mass. The inherited `D^{1/8}` reserve concerns internal rows, not these exterior owners. Do not multiply this bound by any standalone full forest or abundance price that buys these same rows again.

For each row, enumerate the specified finite even head, skipping exactly the exponents whose sigma has a forbidden prime. Beyond the head, minimize `W` over **all** even exponents with `r^h≤10^2400` (hence `h≤5030`) or terminate only after a verified monotone tail: its numerator `r^{20h}` increases and the two valuation factors admit a uniform LTE ceiling, so the tail cannot beat the current minimum. Ignoring unnamed children on the tail only weakens the bound. The [independent replay](Independent.py) recomputes exact sigma valuations directly by modular numerator tests with denominator cancellation, rather than the historical per-order price evaluator, and checks exact rational agreement for all 960 trees. The improved bank itself is reconstructed by historical code. As in the previous packets, the [1/8 theorem](../../Dec02Frontier2400/Reserve8Proof.md#L1-L11) is a named separate prerequisite; this packet does not replay its multihour capacity calculation.

With `w` the product of branch minima and the inherited residual loss bounded by `2^k` at scale 20, strict exclusion is the exact integer comparison

\[
 X^{40}D^5 (Y/m)^{78} q^{200}\,\operatorname{num}(w)^2
 >10^{96000}2^{2k}\,\operatorname{den}(w)^2.
\]

### Measured ablations

| Actual return of `σ(q^5)` | Old residual | New direct | New finite split | Remaining |
|---|---:|---:|---:|---:|
| `(0,0)` | 820 | 809 | 11 | 0 |
| `(0,1)` | 3 | 3 | 0 | 0 |
| `(1,0)` | 130 | 126 | 4 | 0 |
| `(2,0)` | 6 | 6 | 0 | 0 |
| `(3,0)` | 1 | 0 | 1 | 0 |
| **Total** | **960** | **944** | **16** | **0** |

The [directed-log comparator](Comparator.py) reports conservative six-place log10 intervals, not proof premises:

| `q` | Already priced 39/20 / 1/8 floor, no named add-on | Complete direct roots | Finite-head certificate |
|---|---:|---:|---:|
| `7077449` | 2350.144867 | **2471.506871** | not needed |
| `321413` | 2337.614490 | 2395.260741 | **2436.507920** |

At `q=7077449`, named roots are `3,29,43,67,1627,43573,86587,433981,5719261`. The forced base `5` can have a negative minimum net value, so is left in the bank. At `q=321413`, the direct roots are `3,4597,53569,3467713,7490827`; a finite split at `7490827` at exponent 2 forces `577` and `32416231447`, with all legal higher even exponents covered. The weakest certified direct and split floors are respectively `2400.773204` at `578453` and `2403.855563` at `219017`; all comparisons are strict. The table gives ablations against the shared reserve operation, not a claim that the previous search did not use any named roots at these bases.

## Reproduce

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/NearPilot/Replay.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/NearPilot/Independent.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/NearPilot/Test.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/NearPilot/Comparator.py
```

The [receipt](Forest.json.gz) has SHA-256 `ff1a153e32eae5113a7046f17a690ca58f626d6c2efa14c267ce819649f10e11`; standard isolated replay ran in 8.100 s, independent dual arithmetic in 8.469 s. [Negative tests](Test.py) reject omitted or repeated bases, duplicate owners, rebate-refund owners, and out-of-head additions. Optional [discovery](Find.py) under Python with SymPy regenerates the exact packet without a local hint file, in 9.944 s on this host. The verified boundary is tied to this pinned omission ledger: no claim is made about unqualified near pairs, separate higher bands, or any root key/shard.
