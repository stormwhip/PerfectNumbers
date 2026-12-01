# Expanding the 22 previously unexpanded (7,12) parent prefixes

**Scope.** The frozen [Residual4](../../GeminiMorning2400/Key7x12/Residual4.json#L1872) (SHA-256 `e6d4d5403d4ccaf2af95ac2c72e3de5e168b49663e83a1551310fb5f1dadafd1`, checkout `b432094fc9f9811f2a35c4e36bad1884f19ba519`) has 55 open parents: 33 already expanded to 154 surviving exact exponent cells and 22 represented by `null`. This packet concerns only the 22 `null`s. It replaces each by a **complete partition into explicit retained exact-exponent obligations and proved rejections**, not a claim that any retained exponent is realizable. It closes **zero parents**; neither the 1,069 retained obligations nor the finite pre-filter exclusions are to be added to an existing count of closed residual cells. No shard or canonical key closure follows.

## Proof rules

Let `N ≤ B = 10^2400` be odd perfect in canonical key `(7,12)` (`19 ∤ N`). Every target row is exactly `[(7,12),(16148168401,42),(173,j),(3,v)]`, for its frozen tag `(42,j,v)`. All these bases are checked prime. Note `sigma(7^12)=16148168401` and `173 | sigma(16148168401^42)`. Since the targets all have `v ≥ 2`, `5 ∤ N`: `sigma(7^12) sigma(3^2)·6 > 2·7^12·3²·5`.

For fixed exact rows, let `X` be their product, let `S` be their product of geometric sums with the unique factor 2 removed if the Euler row is fixed, and let `D` be `S` stripped of **all** factors with bases in the fixed rows. Then `X·D | N`. For each target the verifier reconstructs the pivot `p` as the largest deterministically proved prime it finds among a fixed sieve and the listed extra primes; it checks `p | D`. With `m = v_p(D)` and `R = X D/p^m`, the first integer `T ≥ m` with `R p^T > B` gives the entire strict size tail `a ≥ T`; the verifier checks the preceding inequality is non-strict whenever `T > m`. Below `T` every exponent from `m` is classified exactly once. An odd exponent is allowed only on an Euler-compatible base `p ≡ 1 (mod 4)`, at exponent `a ≡ 1 (mod 4)`.

For each legal shape below the tail, substitute the exact row `(p,a)` and check forbidden prime divisors, fixed-row valuation capacities and raw mass. Further bounds use the named prime divisors of the new `D`, obtained by exact GCD and valuation arithmetic. The unsplit cofactor remains charged only at its compelled multiplicity, without any primality or squarefreeness assumption. For each named root the proof finds the least compatible ordinary exponent and (if eligible) least Euler exponent, subject to the exact existing-row capacities, forbidden set, and raw-size cap. Since at most one root can be Euler, it tests each such assignment plus the case with no named Euler root (which is necessary if Euler is outside these roots). Within a mode both the mass and abundancy are nondecreasing in the component exponents. A mode is rejected if it has no compatible exponent for a required prime, exceeds `B`, or forces abundancy strictly greater than 2 by integer cross-multiplication. A child is rejected by this stage only if **every** mode is rejected. The retained list makes no claim to exhaust arithmetic restrictions beyond these tests.

## Replay and results

Run from the workspace (or place the four files together in the frozen checkout):

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/Verify.py
```

The [entrypoint](Verify.py) and [arithmetic implementation](DomainCore.py) use only the Python standard library, read the SHA-256-pinned baseline and [Domains.json](Domains.json), and regenerate and compare the entire certificate, including each rejection label and exponent. The certificate hashes to `c5aa8315bcd4db4874baccbd73018690ddc912e3d0a971055fca07a0a440d773`. All factor bases are deterministically checked with the seven-base Miller–Rabin set valid for integers below `2^64`; external factoring and probable-prime labels are not acceptance inputs.

Cold result: **22** exact pivot domains, **22** strict infinite tails, **4,332** explicit rejects below the raw tails, **958** retained ordinary exponents, **111** retained Euler exponents (**1,069** total). Largest pivot `9460375336977361`; raw tails range `93`–`342`. The common 425-digit unsplit cofactor `sigma(16148168401^42)/(43·173)` is not used as a pivot and gives no closure credit. Forest search is separate from this domain certificate.
