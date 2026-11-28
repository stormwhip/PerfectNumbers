# Overnight19-222 — canonical `(19,222)`: verified reduction, strict bounds, obstruction

**Status: `NON_CLOSED` (no key closure, no shard closure, no closure claim).**
Frozen baseline `495c59f55456a70994ce7848487e0c4e262c1984`, hypothesis: `N <= 10^2400` is an
odd perfect number with canonical root 19 (root 19 is the absent-root class) and `19^222 || N`.
All new files live under `Research/AstraFinalAfternoon2400/Overnight19-222/`; no shared file was
edited.

## 1. Result

Exactly five exact branches remained open at the start of the night, and exactly the same five
are open at the end. For each of them a **strict, machine-checked** lower bound on `N` is
provided; all five are **below** `10^2400`, so none is excluded. The bounds are the best that
could be constructed from the entire sealed forest corpus plus fresh compulsory sigma-chain
extension:

| branch `(f,g;j)` = `(v_t, v_r, v_q)` | third prime `q` | base `X*D` | best strict lower bound (both recurrences agree) | shortfall |
|---|---|---|---|---|
| `(1,22;2)`   | `3789992812027`                 | `10^1030` | `10^1605` | 795 digits |
| `(1,22;16)`  | `3789992812027`                 | `10^1382` | `10^2224` | 176 digits |
| `(18,2;10)`  | `108501737266216818637411`      | `10^1485` | `10^1714` | 686 digits |
| `(18,22;6)`  | `108501737266216818637411`      | `10^1684` | `10^2189` | 211 digits |
| `(18,22;10)` | `108501737266216818637411`      | `10^1868` | `10^2311` | 89 digits |

`t = 7579985624053`, `r = 3705121363`. The second independent recurrence (`PivotCheck.exact_leaf`)
gives the same decimal floor for every branch; the unrounded integer comparisons are strict in
both directions (`< 10^2400`, not `<=`).

## 2. Reduced acceptance packet

* [`Overnight19222.json.gz`](Overnight19222.json.gz) — SHA-256
  `11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b`,
  128533 bytes (`gzip` mtime pinned, rebuild is byte-identical).
  Contains the five exact prefixes, their forest certificates
  (roots / owners / head), both recurrence floors, and 409 embedded integer ECpp chains.
* [`VerifyBounds19222.py`](VerifyBounds19222.py) — SHA-256
  `c8a764da9d1a55ed3b095e739ea61d5434827555c0728868b4702b79b9f3d180`.
* [`CheckBounds19222.py`](CheckBounds19222.py) — SHA-256
  `14183d363138e83dc25c40fab62c38bce368346f2921c970f11d63df276fc519`
  (independent rechecker; does not import Compose/PivotCheck forest code).

Cold replay from the repository root (recorded outputs in `verify.out.txt`, `check.out.txt`):

```text
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight19-222/VerifyBounds19222.py
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight19-222/CheckBounds19222.py
```

Both exit **0**. The verifier prints the reduction lines, the five branch bounds, the conditional
statements of §5 and `VERDICT NON_CLOSED`; the independent rechecker reproduces every decimal
floor bit-for-bit.

## 3. What the verifier independently re-derives (no frozen-domain trust)

Every domain is rebuilt from the frozen constants by exact geometric sums, `lcm`/`gcd`, Euler
legalities and the strict monotone raw-size tail (the method of `Audit/Check222F2Union.py`), then
cross-checked against the SHA-256-pinned sealed partition:

| level | recomputed domain | strict raw tail | check |
|---|---|---|---|
| first pivot `t` under `19^222` | 53 exact values | 144 | matches Forest222.md (53 / 144) |
| second pivot `r`, first `f=1` | 47 values | 192 | — |
| second pivot `r`, first `f=18` | 36 values | 146 | — |
| third pivot, second prefix `(1,22)` | 28 values | 113 | = frozen 24 children + 4 left |
| third pivot, second prefix `(18,2)` | 14 values | 60 | = frozen 7 children + 7 left |
| third pivot, second prefix `(18,22)` | 10 values | 44 | = frozen 4 children + 6 left |

The sealed-tertiary partition (`Research/FinalNight2400/Root222/ThirdForests.json.gz`,
SHA-256 `5482cb10473208a120058f656c2942237cd220babebee7118ccd96e75c612900`) and the accepted
overlay packs are SHA-256-pinned in the packet. Removing the frozen covered children and the
accepted overlay exclusions from the recomputed domains leaves exactly

```text
(1,22) -> {2,16};   (18,2) -> {10};   (18,22) -> {6,10}.
```

Bound artifact SHAs pinned by the verifier: `Forest222.json.gz`
`4f5d3a75…941440`, `Forest222Stage2.json.gz` `10688cbd…f6dae0`, `Last18And1222.json.gz`
`15bcab20…10b970`, `Extra18x222.json.gz` `6bbeb54c…da850d`, `First1Minor222.json.gz`
`27f7e65f…324586`. Their exclusion content is an accepted dependency (the reduction chain is:
recomputed domain = frozen split; accepted overlays cover the split remainder minus the five).

## 4. Why the branches resist (obstruction)

For each branch the state is `X = 19^222 t^f r^g q^j`,
`D = odd(sigma(X))/gcd(X, odd(sigma(X)))`, `gcd(X,D)=1`, `X*D <= B`. The joint-conservation
decomposition of `D` is a product of the cyclotomic blocks
`Phi_223(19)/(t r)`, `Phi_19(t)/w`, `Phi_23(r)`, `Phi_{j+1}(w)`; the only blocks that differ
between these five branches — and the only unexplored mass — are the published partially
factored (`CF`) values

* `Phi_17(U)` cofactor, **195 digits** (`U = 3789992812027`), used by `(1,22;16)`;
* `Phi_7(V)` cofactor, **124 digits** (`V = 108501737266216818637411`), used by `(18,22;6)`;
* `Phi_11(V)` cofactor, **224 digits**, used by `(18,2;10)`, `(18,22;10)`;
* `Phi_3(U) = 3*7*313*P` is fully factored (`P = 2185310438950268819209`).

No prime factor of these cofactors is available from the sealed ECPP corpus: all 213,251
harvested certified primes and all 3,923 primes from the `ECPP/` directories were tested against
the five `D` — only the known small primes (`3,7,11,29,127,139,307,313,2677,9181,629311,130817`)
and `P` divide any of them. Consequence (verified numerically, not a proof): a forest certificate
can only grow the bound through **new** prime divisibility of these `CF` cofactors; their
factorisation is outside reach of the available deterministic/short ECM tooling tonight.

What was actually tried (all applicant-side, not acceptance input):
1. all 48,644 forest structures in `Research/**/*.json.gz` transplanted into each state;
2. a from-scratch compulsory sigma-chain builder (`FreshBuild.py`, sympy factoring of
   `odd(sigma(z^f))` on the minimising witness path);
3. donor + fresh union merges (`MergeForests.py`), greedy donor polishing over the
   Root222/Nineteen/Seven corpus (`Polish.py`), and shared-factor re-parenting (`Reparent.py`);
4. against the final forests the sigma-factorisation continuation saturates: every fresh factor
   found is already a forest node (rejected as `dup`), so no further strict gain is available
   without new large factorisations.

The resulting bounds are `10^1605, 10^2224, 10^1714, 10^2189, 10^2311` — i.e. the sealed
correctness machinery plus every cheap extension remains 89–795 decimal digits short.

## 5. Rigorous conditional (scoped) exclusions

For the two branches with the largest forced mass, a parity-amplification argument gives a
machine-checked conditional exclusion. Let `D = k g^2` with `k` squarefree and `g^2` the largest
square dividing `D`.

**Lemma.** If the Euler prime of `N` does not divide `D`, then `N >= X*D^2/g^2`.
Proof: `D | N` and `gcd(X,D)=1`. For every prime `p | k`, `v_p(D)` is odd, so `v_p(N)` is an
even integer `>= v_p(D)+1`; for `p | g^2`, `v_p(N) >= v_p(D)`. Multiplying the forced prime
powers with `X` gives `N >= X*D*k = X*D^2/g^2`. ∎

Hence `(18,22;6)` is impossible if `g <= 10^51` and `(18,22;10)` is impossible if `g <= 10^189`
(the verifier checks the unrounded integer inequality `X*D^2 > B*G^2` for `G = 10^51`, `10^189`).
Equivalently, each of these two branches **forces** either `Euler | D` or a square divisor of the
explicit integer `D` with root above the stated threshold. These are conditional exclusions, not
closures.

## 6. Files

| file | role |
|---|---|
| `Overnight19222.json.gz` | frozen acceptance packet (5 forests + 409 ECpp chains + sealed SHAs) |
| `VerifyBounds19222.py` | acceptance verifier: domain re-derivation, forest validation, both recurrences, prime evidence, reduction join, conditional arithmetic |
| `CheckBounds19222.py` | independent rechecker: own state/forest/DP implementation |
| `BuildPacket.py` | packet assembly (applicant) |
| `FreshBuild.py`, `Polish.py`, `Reparent.py`, `MergeForests.py`, `mkstart.py` | discovery tooling |
| `verify.out.txt`, `check.out.txt`, `build.out.txt` | recorded cold outputs |
| `*_tmp.json`, `start_ext.json` | frozen discovery inputs to packet assembly |
| `PROGRESS.md` | time-stamped progress |

Not claimed: complete closure of key `(19,222)`, of shard `P19_I00046`, or of any first/second
prefix beyond the accepted frozen status. Nothing here uses withdrawn PR #11 arithmetic or
unverified factor labels: every prime in a certificate is either `< 2^64` (deterministic
`PrimeCheck.prime64`) or certified by an embedded ECPP chain replayed exactly once.
