# First-fiber certificates: (19,18) and (7,18)

**Both keys remain open.** At `N <= 10^2400`, exclude 12 of the 38 arithmetic-live first fibers for canonical `(19,18)`. For `(7,18)` (`19 ∤ N`), revalidate 32 historical first-fiber exclusions, and provide a partial V22 tree and an independent necessary Euler-window restriction within `h=58`. No key, shard, or divisibility-lifted claim is made.

## Whole first domains

For `(p,18)`, `A=σ(p^18)`, and a certified prime `q` with `v_q(A)=1`, set `f=v_q(N)`. Necessarily `p^18 (A/q) q^f | N`; enumerate all `f>=1` while this lower bound is at most `10^2400`, stopping at the first strict monotone tail. Within the finite interval take `X=p^18 q^f`, `S=Aσ(q^f)`, and `S_o=S/(1+[f odd])` on the Euler-compatible rows. Reject if parity is incompatible, a canonical banned prime divides `S_o`, a prime in the exact prefix receives supply beyond its exponent, `S>2X`, or `X(S_o/gcd(S_o,X))>10^2400`. Equality is retained. Once fixed-prime oversupply is rejected, `S_o/gcd(S_o,X)` is coprime to the fixed primes. These are exhaustive disjunctions for the *scope*, not existence claims for remaining exponents. [Replay.py](Replay.py) compares the result of a standalone integer implementation to the frozen Compose implementation.

| Key | Compelled first pivot `q` | Raw strict tail | Arithmetic-live firsts | New complete exclusions | Remaining |
|---|---:|---:|---:|---|---:|
| `(19,18)` | `109912203092239643840221` | 104 | 38 | `14,21,29,32,34,41,44,45,46,48,49,50` | 26 |
| `(7,18)` | `4534166740403` | 189 | 44 | none | 12 after 32 historical exclusions |

For `(19,18)`, `A=q`; the new [ECPP registry](Registry.json) certifies this 77-bit prime and the large satellites actually needed by the proof files. `f=14,29,44` close by minimum abundancy. `f=46` has 1,767 checked closed leaves (including 49 V22 `forest` leaves); `f=49` has 47 (including 7 V22 `forest` leaves). `f=45` is a single strict V22 `size` leaf using proven factors of the fixed sigma output. The other complete certificates use exact combinations of split, pricing, abundance, size, and conflict. Searches were bootstrapped with frozen donor and local factor-index hints, but the acceptance verifier uses none of those hints as premises; it recomputes compulsion, primality, all branch domains, and each leaf inequality. The live residual is `[1,2,4,5,6,8,9,10,12,13,16,17,18,20,22,24,25,26,28,30,33,36,37,38,40,42]`.

For `(7,18)`, `A=419q`, and `q` is proved by deterministic MR64. The replay verifies 30 frozen [Low18 forest fibers](../../FinalNight2400/LowSeven/Low18.json.gz). It then independently runs both stock integer forest recurrences on the frozen [`h=8` certificate](../../FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json), obtaining strict 8103-bit bounds, and re-executes the relevant pinned Gemini [submitted arithmetic](../../GeminiFrontier/November28/Submitted.py) for `h=66` under the separately reviewed [quadratic-reciprocity argument](../../GeminiFrontier/November28/Review.md). The SHA-256 pins on historical text inputs are checked after normalizing CRLF to LF, restoring exact bytes on a Windows checkout. Residuals are `[2,4,6,12,22,28,30,36,40,42,46,58]`.

## `(7,18)`, `h=58`: two partial results (not additive)

1. [V22 tree](Certificates/P7f58.partial.v22): independently checked 16,453 closed leaves and 667 open leaves, with 216 exhaustive splits, 12 strict forest endpoints, and one cyclotomic quota endpoint. Open leaves remain open; these counts are for this tree, not distinct first fibers. `--open-queries` prints the verifier-derived residual prefixes.
2. Put `t=4534166740403`, `X=7^18t^58`, and `D=419σ(t^58)`. The reviewed Gemini weight-12 square-atom bound, applied to this prefix with demand 57, leaves only windows `i=v_t(q_E+1)=51,…,57`. The Euler factor `q_E` is exterior to `D`: it exceeds 419, and since `q_E ≡ -1 (mod t)`, quadratic reciprocity gives `(t/q_E)=-1`, whereas `q_E|σ(t^58)` would force `t` to have odd order modulo `q_E`. In those seven windows `X D (2t^i-1)^5 > 10^2400`, excluding all higher Euler exponents. Thus `v_{q_E}(N)=1`.

   Since the two fixed rows do not supply exterior `q_E`, an ordinary exact prime power `r^g` supplies it. This entails `q_E ≤ σ(r^g) < (3/2)r^g`. Also `X D q_E r^g/gcd(D,r^g)` divides `N` by least-common-multiple accounting. With `q_E≥2t^i−1`, this forces

   `gcd(D,r^g) > 2XD(2t^i−1)^2/(3·10^2400)`.

   Exact arithmetic yields strict lower bounds `10^k` with `k=[377,402,428,453,478,503,529]` respectively. Write `d_r=v_r(D)`. If `d_r=0`, there is no overlap; if `d_r=1`, the required overlap gives `r>10^k`, but the unpaid factor `r` from the ordinary exponent `g≥2` then implies `N≥XDq_E r>10^2400` in every window. Hence a supplier must satisfy `d_r≥2`. The proved primes `419` and `1657512883366138664291` each occur exactly once in `D`; the source thus has `r²|A'` in the remaining 713-digit cofactor `A'=σ(t^58)/1657512883366138664291`. In fact `r^min(g,d_r)>10^k>sqrt(A')`: at most one distinct candidate base can meet the overlap requirement in any hypothetical completion (two such powers would have product exceeding `A'`). The replay proves `A'` composite by a base-2 Fermat witness, verifies it is not a square, and tests every integer `118k+1` through `10^7`. Every prime divisor has order 59 modulo that prime (a divisor of `t−1` would have to be 59, which is excluded), hence is `1 mod 118`. The scan proves every prime divisor of `A'` is strictly greater than `10^7`; it does **not** assert squarefreeness or exclude the required large repeated prime. The V22 tree has not been intersected with these seven windows.

## Replay

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/LowKeys/Replay.py
```

The cold local run exited 0 in 34.869 seconds; see [Receipt.jsonl](Receipt.jsonl). Replay requires no external package, network, WSL, binary producer or scratch state. Discovery scripts (`Prepare.py`, `Donors.py`, `RootHints.py`, `Search.sh`, `Promote.py`) are optional; they use local factoring tools and an optional read-only WSL factor bank. All scratch material is ignored under `Work/`.
