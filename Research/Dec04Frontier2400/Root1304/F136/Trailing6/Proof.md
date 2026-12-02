# Complete first fiber `(13,4):136`

For an odd perfect number `N ≤ 10^2400`, use the canonical absences `19,7,11,31` and exact `13^4,30941^136`. The [checker](Check.py) composes the original three high [exclusions](../Receipt.json) with the exact [exponent 10](../Trailing10/Receipt.json) and [exponent 12](../Trailing12/Receipt.json) exclusions under `Q=130499706228654658170271427`. This leaves exactly `v_Q=6` to test.

At this exact branch, deterministic MR64 and exact arithmetic prove that 197 and 211 each occur once in `σ(Q^6)` and in the compulsory product. The 153-digit quotient is not used as a prime or assigned a factorization. The other forced roots are `1097`, `3320566819`, `92415556026500867`, also of compulsory multiplicity one. Only 1097 among these five roots may be the Euler base: 197 would emit forbidden 11 in any Euler valuation, and the other three are `3 mod 4`. This does not rule out an Euler prime outside these roots.

The [direct forest](Packet.json) uses these five roots, 216 conditional owner edges and 41 ECPP subjects. The independent integer recurrences agree on a strict bound above `10^2400`, with base-10 floor **2406**, without further splitting. The [receipt](Receipt.json) records no remaining branches at this first fiber. It does not claim closure of the key or a shard. The [tests](Tests.py) check exact composition, forest weakening, and incorrect root premises.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Trailing6/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Trailing6/Tests.py -v
```
