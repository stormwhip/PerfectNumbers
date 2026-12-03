# Exact `(19,46).q10.f16.h190` cell

The [cold replay](Replay.py) excludes an odd perfect `N≤10^2400` with exact components `19^46`, `Q46^10`, `4098026841288271^16`, and `23^190`, where `Q46=(19^47−1)/18`. The proof does not assume an Euler position or exponent, any additional bans, or a lower-height closure.

## Nonempty exterior window

The prior empty-window test first stopped at depth 110. Its seven raw terms `(2+4i)·23^110−1` (`0≤i≤6`) all fail the base-2 Fermat test. The new checker continues to enumerate **every** exterior linear window at the actual seed. Only depths 110 and 109 are nonempty, with 7 and 155 raw terms respectively. Of those 162 terms, 154 fail base 2, seven belong to a deeper return, and one remains after these filters. The candidate and witness classifications are independently recomputed and digest-pinned.

The remaining candidate is `q=150·23^109−1`. Its net missing return is 75, and its simple bound does not exclude it. It need not be certified prime: an exterior counterexample would give the exact Euler component `q^1`, which is contradicted by a 27-node ordinary-satellite search. With Euler already assigned at `q`, every forced small prime has an even valuation. The checked tree recomputes `X`, `σ(X)` and the residual `D`; at each node it either gets a valuation contradiction, exceeds the size bound (including all certified named parity supplements), or enumerates **every** affordable even exact valuation of a named forced prime. The root has forced factors 3 and 5. Unfinished leaves and the node budget fail closed. The search uses an exact sieve only and does not treat a probable-prime result as evidence.

## Internal coverage and scope

The checker rederives 1,145 nonlinear roots and 82 wide internal lattice calls. It reuses authenticated intervals from h212 (674), h210 (174 lattice and six direct), h208 (18), h204 (17), h198 (28), h196 (14), and h192 (26), only by overlap in matching progression coordinates; any divisor hit is clipped and screened. Another 389,121 direct probes and 22 exact fresh gaps cover the remainder. All gaps lie in the 1,899-bit residual `Φ11(Q46)/94254617349630233`, have width at most 410 bits and are independently rederived from the seed. The [323,088-byte archive](H190.json.gz) contains 47 fresh tiles with largest attempted dimension 16 and scaled matrix entry 16,292 bits (SHA-256 `e6212e2744c34089c34cc27a4fb6a602f19ae98923cdae0648bd71b35849bb93`). [Dyadic discovery](Discover.py) proposes polynomials; [cold replay](Replay.py) checks the exact bounds, memberships and roots without FLINT.

The [h196/h192 scoped inventory](../Neighbor196/Readme.md) had 90 remaining `f16` heights; this distinct cell leaves 89 in that inventory, not a parent or key closure. No lower height is claimed. At h186 the same 814- and 1,899-bit blocks retain orders 17 and 11; the new 73-bit order-17 block changes the inventory, rather than invalidating those prior order deductions.

```text
python -I -S -B Research/CHGN2400/Neighbor190/Replay.py
python -I -S -B Research/CHGN2400/Neighbor190/Test.py
```
