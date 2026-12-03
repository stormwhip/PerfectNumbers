# x36 paid-emitter preflight — open

At the original exact h6 triple `(2,719850697,36)`, the [same paid projection](HighAnchor2.py) yields 13 authenticated named owners, nonlinear lower floor 2483, and no named Euler or named ordinary-emitter placements. However, there are **158** remaining internal block positions and **17,457** fresh ordinary-emitter return-pair envelopes. The two peeled block-emitter counts are **78,283** and **64,892** (single-residue subset 11,663 and 5,429). Therefore the grouped two-block CRT closure used for x40/x42 is not complete in this case. The [driver](Anchor2X40CRT.py) returns an open projection and does not start the block-only scan.

The exact secondary sigma has compulsory known factors `223·2887·12211·4178633` and a remaining 303-digit composite. Bounded Pollard p−1 stage 1 at 75,000, bases 2 and 3, returned gcd 1 for that tail. No ECM or other branch search was run. This is a preflight only and adds no closure credit.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/Anchor2X40CRT.py --x36
```
