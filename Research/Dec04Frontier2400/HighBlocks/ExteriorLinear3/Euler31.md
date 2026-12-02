# Complete top tail with Euler return exactly 31 and emitter return zero

In `(31,268):f102` under the canonical size horizon and bans, assume `q∥N`, `q>10^8`, `q∤DX`, and the true fixed-target return from the Euler row `q+1` is **`M=31`**, so `v₃₁(q+1)=1`, `v₃₂₂₉(q+1)=0`. The unique ordinary emitter is exterior to `DX`, with `r≤10^8`, and has **`K=1`**, zero actual return at both fixed targets. Then **`q<2255734225802465968941246705`**. This is not the [opposite mixed-return subcase](Mixed31.md), and neither result gives a whole origin closure.

Use the same [disjoint reserve, raw loss bank and omitted-emitter premium](Proof.md). With the exact emitter input separately paid, the fixed-target demand on all remaining ordinary rows is `Y/31`, due to the **Euler** contribution only. The resulting bound is `F(qr^h)^40 ≤ H·31^78`, hence `qr^h≤W₃₁=floor((H·31^78/F)^(1/40))`. At the lower endpoint `L=1+floor(sqrt(W₃₁/2))`, every `q≥L` forces `σ(r^h)=q`: the odd quotient is a positive odd integer, and a quotient at least 3 would imply `3q≤σ(r^h)<3r^h/2≤3W₃₁/(2q)`. In particular this excludes the whole proposed upper tail if the pure case fails. It does **not** use `31|σ(r^h)`; that would contradict the assumed emitter return.

The full output being prime forces the length `h+1` prime. Also `L·3^58>W₃₁` independently gives `h≤56`, without using the zero-return height cap. The exact size windows before the mod-31 filter are:

| `h` | Integer base window |
|---:|---:|
| 4 | 6,891,631–7,515,376 |
| 6 | 36,215–38,367 |
| 10 | 544–562 |
| 12 | 191–195 |
| 16 | 52–52 |

The [cold checker](Euler31.py) derives the roots of `Φ_{h+1}(r)+1` modulo 31 independently for each such length. In particular, at height four the sole root is 28, and its unique lift making the Euler return at least squared is 400 modulo 961, which is forbidden. After all exact scope checks there are 719 height-four rows and three height-six rows; none at the other heights. Explicit strong compositeness witnesses reject 665 rows, including all three at height six. Modulo 31 alone is not enough to close the tail.

For every remaining row the verifier prices ordinary owners of **`(q+1)/62`**, excluding the prepaid 31. In 56 cases a single proved large exterior prime suffices with the small premium retained; in the one smooth case the entire small premium is dropped and all distinct forced owners of the fully factored quotient are priced instead. The `31^78` multiplier is retained in every comparison. The ledger cannot omit an arithmetic survivor, and verifies large satellites via deterministic 64-bit primality or recursive Pocklington. The [ledger](Euler31Ledger.json) has LF-normalized SHA-256 `f8590724421e453abc498991010a4daa0a012960c8cb4460c480a653c9bf48e0`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Euler31.py
```
