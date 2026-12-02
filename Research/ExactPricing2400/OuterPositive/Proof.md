# Exterior fifth-power origin above `10^8`: positive *actual* return

We treat `31^268 || N`, `3229^102 || N`, canonical bans `7,11,19`, `N≤10^2400`, and Euler component `q^5 || N`. The additional premises are:

* `q>10^8` and `q∤D`, where `D=(σ(31^268)/3229)·σ(3229^102)` is the product of the two rough compulsory blocks;
* `gcd(q+1,31·3229)=1` (origin in the linear coordinates);
* `i+j>0` for `(i,j)=(v₃₁(σ(q^5)),v₃₂₂₉(σ(q^5)))` (positive return in the **actual** fifth-row coordinates).

This is disjoint from the previous zero-return outer proof and all near bands. As required, the finite verifier does not test any base in `10^7<q≤10^8`. It does not touch internal Euler bases or linear Euler layers. All counts below refer to actual distinct bases under these hypotheses, not to complete keys/shards.

## 1. Exact upper tail collapse

Put `P=31`, `S=3229`, `X=P^268S^102`, `Y=P^268S^101`, `m=P^iS^j`, and `B=10^2400`. The fixed rows already emit one copy of `S` and no `P`, so `Y/m` is the exact residual ordinary return. The [historical 39/20 ordinary price](../../Conserved2400/D/Proof.md#L17-L27), [improved two-rebate loss bank](../../DualKeyBreakthrough2400/B/Rebate.py#L15-L29), [1/8 reserve](../../Dec02Frontier2400/Reserve8Proof.md#L1-L11), and verified `q>10^8` [ordinary premium](../../Conserved2400/D/Proof.md#L13-L17) give

\[
 X^{40}D^5(Y/m)^{78}q^{200}10^{1680}\le B^{40}2^{2k(i,j)}.
\]

Here `k(i,j)` is the usual upward rounding at capacity `(268−i,101−j)`, and is at most 237. The checker confirms that neither of the two rebate parents nor either of their children can be the Euler row under this origin-plus-positive condition. The 1/8 reserve is a named prior theorem: this packet does not rerun its multihour capacity verification. In this comparison the premium comes only from actual ordinary bases `≤10^8` and is accounted for over their already-subtracted return price; it is not an additional raw small-prime size bound.

Write

\[
 \sigma(q^5)=(q+1)(q^2+q+1)(q^2-q+1).
\]

At either target `t∈{P,S}`, if there is positive return, `ord_t(q)` is 3 or 6: orders 1 and 2 cannot produce it (length 6 is coprime to `t` and `q+1` is a unit). The quadratics cannot both vanish at `t`, and their derivative is nonzero, so each productive order has exactly two simple roots. The return height is `v_t(q^(t−1)−1)`, with **no index shift**. The hypotheses of [Nielsen Lemma 3.3](https://mathdept.byu.edu/~pace/BestBound_web.pdf) hold because `t<10^4`, neither target is the exceptional 7, and `q<10^1000` follows already from `q^5≤B`. Thus `t^v≤t²q`; the inequality remains valid when the coordinate is zero. Simultaneous estimates concern what the same row can emit, not separate source mass charges. Substitute `m≤(PS)²q²` and `k≤237` into the size comparison. The remaining power of `q` is `200−156=44`, giving the exact integer cap

```
q ≤ 230065450692363720059380846265155272007811358818300570.
```

For every coordinate permitted by that cap and the two Nielsen bounds, recompute its exact class affordability via a 200th integer root. At each positive coordinate enumerate all four Hensel lifts of the simple order 3/6 roots to the prescribed height. The progression condition is initially `v_t≥h`; the census subsequently enforces equality, including the zero coordinates. In conjunction with the ban 7 and Euler `q≡1 mod4`, the code checks the elementary reduction `q≡1 mod28`. CRT intersects each surviving class and its affordable interval without truncating its multiplier. It leaves only **23 nonempty integer class windows** (counted by return coordinate) and **1,016,239 integer progression representatives**, every representative at most **19,020,681,547,954**. This is an unconditional cap within the stated exterior, positive scope, and uses no unsupported primality test. The final exact sigma, bans, primality, and exterior checks give **78,809** distinct bases in 15 classes, at most **417,503,525,237**. All prime tests here are in the certified range of the deterministic prime kernel. Up to the roughness threshold, exteriority also follows from roughness, but above it the verifier still tests divisibility directly.

## 2. Named disjoint prices

For an exterior ordinary owner `r` use its true sigma return `u`, and the net factor `r^(20h)/u^39`; minimize this over a finite legal head and the *full* remaining feasible even exponent tail. Every named occurrence is tied to an exact parent output and credited at its full valuation, rounded to an even recipient exponent. At fixed `q^5` nobody in these named trees can occupy the Euler slot. No owner may divide either rough block or be fixed, banned, the Euler base, or a rebate parent/child. Owners are globally distinct, even across mutually exclusive head alternatives. Tail calls use the [full ordinary net minimizer](../../Dec02Frontier2400/FastOriginNet.py), whose monotone stop is certified by a uniform ceiling on the sigma return. A head child is charged only if the parent output at that exact exponent forces it. A named minimum must be nonnegative in log scale; all unnamed rows are left in the historical bank.

Two alternative ways of accounting are checked per candidate. In the first keep the `10^42` premium and require every named root and descendant to be `>10^8`, so the named owners are disjoint from the rows that pay it. In the second drop the premium entirely and permit named ordinary owners at any size. In both, `D^5` and the old ordinary bank remain unchanged, and there is no additional raw sigma-output or forest charge. A witness is a strict integer comparison, not a decimal-floor argument. Every named base `<2^64` is checked deterministically, and larger named bases come with Pocklington witnesses; conjectural primality is never a proof input.

## 3. Result and ablation

The [complete packet](Outer.json.gz) has strict witnesses for all **78,809/78,809** bases in the exact outer positive scope; no finite residue remains under these premises. All 78,809 turn out to use direct named roots (no finite parent split is needed). Of these, 74,344 retain the disjoint `10^42` premium and 4,465 drop it before charging named roots. Its census is:

| Actual return `(i,j)` | Certified bases | Actual return `(i,j)` | Certified bases |
|---|---:|---|---:|
| `(0,1)` | 4,225 | `(0,2)` | 28 |
| `(1,0)` | 60,189 | `(1,1)` | 2,348 |
| `(1,2)` | 16 | `(2,0)` | 10,197 |
| `(2,1)` | 311 | `(2,2)` | 4 |
| `(3,0)` | 1,287 | `(3,1)` | 36 |
| `(4,0)` | 143 | `(4,1)` | 4 |
| `(5,0)` | 19 | `(6,0)` | 1 |
| `(7,0)` | 1 | | |

The packet is 1,378,708 bytes (51 recursively certified large named vertices), SHA-256 `9c6c07393ecb5aefc82a28d69c88d09738ed57e81ca3832d5a5914fb3e2a95fc`. The default verifier requires equality to the regenerated full census. Use `--partial` only for the explicitly labeled 208-base control. In `--dual-tail` it also recomputes each named tail by a separate modular-numerator routine and checks the rational forest cost exactly (all 78,809 agreed; isolated replay 363.794 s on the Windows research host). The coverage gain is relative to the exact positive-actual-return exterior domain after the 39/20 reserve/premium scalar; the zero-return tail, current near bands and interior are all excluded from these counts. The [same-price ablation](Compare.py) independently confirmed that all candidates satisfy the bare reserve/premium inequality (none was already strictly excluded by that scalar) and that all close using just the recorded direct owners. The mandatory complete replay exited 0 in 337.108 s.

## Verification

```
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/OuterPositive/Caps.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/OuterPositive/Census.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/OuterPositive/Verify.py --dual-tail
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/OuterPositive/Verify.py --partial Research/ExactPricing2400/OuterPositive/OuterHigh.json.gz
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/OuterPositive/Test.py
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/OuterPositive/Compare.py
```

The reproducible [high-class receipt](OuterHigh.json.gz) alone closes all **208** candidates with `i+j≥4`, so `i+j≤3` remains and the largest base becomes **128,096,802,401** in that ablation. Its SHA-256 is `ef7d9dd3a608948f07331d996e357d4cc69b1143360e33dd0078e277a71674e9`; cold replay passed in 24.291 s. Detailed census counts and any additional exclusions are reported by [Verify.py](Verify.py). [Discover.py](Discover.py) uses SymPy only for discovery. Nothing below `10^8` or at zero actual return is counted here.
