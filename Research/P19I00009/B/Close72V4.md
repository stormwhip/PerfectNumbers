# Complete h72 primary-owner height four closure

[Close72V4.py](Close72V4.py) starts on the exact original h72 cell with primary owner `854308671269` at height 4. It authenticates the compulsory secondary owner `Q=2381199103376877204150795161` and verifies that the complete immediately compatible height spectrum is exactly `{1,2,4,5,6,8,9,10}`. It replays [seven exact child exclusions](H72V4Child.md) directly, then replays the full placement partition of the single remaining child `v_Q=2`: named/nonlinear Euler classes by the price bank, exterior linear by [named](H72V4Named.md), [free](H72V4Free.md) and [two compulsory carrier](H72V4Carrier.md) emitter classes, and interior linear by the new [exact CRT windows](H72V4Interior.py).

For the last class, an unnamed interior linear Euler prime divides the fixed odd demand with valuation exactly one. The [peeled output](H72V4Carrier.md) has just two pairwise coprime blocks, with cyclotomic indices 13 and 73. At target return `M`, the price caps `q≤10^2400·M²/raw`. Ordinarily the generating index `d` implies `q≡1 mod d`; the prime divisor of the index is checked as a separate exception. Combine `q≡−1 mod M` with `q≡1 mod lcm(4,d)` and apply the reciprocal congruence on `Z/q`. The least positive representatives and exact quotient endpoints leave **zero positive windows** out of **1,843 price coordinates per block**; no candidate division scan is needed.

**Primary height 4 is fully excluded.** Together with the prior [h72 high-owner cut](H72.md) and separate [height-8](H72V8.md), [height-10](H72V10.md) and [height-12](H72V12.md) proofs, this gives exact h72 primary complement **`{2,6}`**. The binder itself establishes height 4 only; replay those predecessor packets to accept the aggregate complement. The original h72 cell remains **OPEN**.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Close72V4.py
```
