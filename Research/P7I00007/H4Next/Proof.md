# Complete exclusion of first valuation h=4, key (7,18)

There is **no** odd perfect `N<=10^2400` with `19∤N`, `7^18 || N` and `P^4 || N` for `P=4534166740403`. This excludes one exact first valuation, not the full key.

## Exhaustive starting domain

The [low-valuation certificate](../Low/Proof.md) already validates all forced primes of `419σ(P^4)` and partitions support into three disjoint cases. `3,5` cannot both occur when `7^18 || N`. Each support starts with 9,815 Euler-legal exponent pairs `(i,j)=(v_A(N),v_Y(N))`, `A=877121779867765511`, `Y=388940209901`. The independently replayed low certificate retains exactly 147, 121, 82 pairs for `3|N`, `5|N`, neither. Here we exhaust **each** of those 350 pairs; an unlisted pair is excluded by Low, not by an assumption.

|Support|Pairs in|Strict size/abundancy exclusions|Need further splitting|Final open|
|---|---:|---:|---:|---:|
|3 divides|147|145|2|0|
|5 divides|121|121|0|0|
|neither|82|82|0|0|

## Forest certificates and split

For every pair fix the four exact components, let `X` be their product, `S` the product of their odd sigma parts, `D=S/gcd(X,S)` after ruling out exact oversupply. Forest roots are prime divisors of `D` or explicitly required support primes; promote all selected forced vertices to roots. A child can contribute only if its owner's actual sigma supplies it, and only with an exponent allowed at the given state. We use the outgoing-residual plus ordinary/Euler forest bound of [Low](../Low/Proof.md), head 100 and exact integer cutoff; the verifier reconstructs every child, valuation, minimization and forest product. For a strict abundancy endpoint use the least admissible exponent individually at every compelled root; monotonicity of sigma-over-number gives a lower bound, independent even if minima cannot all be achieved jointly. No use is made of composite cofactors as primes. There are 1,839 distinct edges shared across the pair forests, not 1,839 forced primes of an individual `N`.

A key exact split is `Φ17(A)` at `i=16`, a product of the 45- and 243-digit primes stored in [FactorHints.json](FactorHints.json). The factors were suggested by [FactorDB](https://factordb.com/index.php?id=1100000000314628648), but their product, compulsory valuations in the fixed sigma output, and ECPP proofs are checked locally; no online answer is a certificate. All other bank, ECM, PARI and prior-forest lookups are likewise discovery only.

The only remaining pairs are `(2,1)` and `(28,1)`, both on `3|N`; the fixed row `σ(Y^1)=Y+1` compels `z=242784151`. Reserve `z` as exact next axis. For each possible e, the other rooted components have a verified lower bound `U` (all ordinary if z is Euler) after removing z's subtree. Multiply by `z^e` and the odd part of `σ(z^e)` stripped of the whole parent vertex pool. This discards descendants rather than charging them twice. Stop only when the bare `z^e U` exceeds the cap monotonically. Both parents leave exactly `{2,6,10,12}`. Rebuild each child after fixing `z^e || N` and validate its forest from scratch:

| `(i,j)` | `e=2` | `e=6` | `e=10` | `e=12` |
|---|---|---:|---:|---:|
| `(2,1)` | strict abundancy | 8032 bits | 8197 bits | 8391 bits |
| `(28,1)` | strict abundancy | 8115 bits | 8367 bits | 8159 bits |

`10^2400` has 7973 bits. The acceptance classifier compares integers, not displayed bit lengths (its products are safely capped at `B+1`). The [pair certificate](Certificate.json) and [split certificate](Deep.json) cover all 350 incoming pairs and all eight children, with zero open leaves.

## Cold verification

From the repository root, standard Python, no `-O`, run:

```
python -I -S -B Research/P7I00007/Low/Check.py
python -I -S -B Research/P7I00007/H4Next/CheckDeep.py
```

The first reestablishes the upstream exhaustive complement. The second [checker](CheckDeep.py) runs the independent [pair checker](Verify.py), reconstructs the exact [split domains](CheckSplit.py), checks the extra [pair](Extra.json) and [split](DeepExtra.json) ECPP chains and [Pocklington witnesses](Pock.json), and requires zero open leaves. Recorded cold second command exit 0, 27.33 seconds: pair survivors `2/147,0/121,0/82`; adaptive leaves remaining `0,0,0`. Discovery scripts are not imported. Neither WSL nor the network nor the 2-GB factor bank is needed to replay.
