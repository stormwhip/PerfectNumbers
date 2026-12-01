# `(31,268)` origin: exact exclusion of Euler exponents 21 and 17

After the [full exponent-25 proof](Origin25Proof.md), the next two `1 mod 4` exponents are 21 and 17. The relevant domain is `v_31(q+1)=v_3229(q+1)=0`. It need not have zero return from the *other* Euler cyclotomic outputs.

- **Exponent 21:** both target orders have gcd 2 with length 22, so there is no return at the origin. The monotone cutoff is `q<254542`. Rebuild 6,756 necessary larger bases and 49 pinned small bases, of which `q=17,29` have independent full exclusions at 21. Pay distinct certified ordinary outputs for the 6,803 remaining bases. The only tight base `q=5` first excludes exponent 2 of ordinary owner `12207031` by a banned factor. Its exponents 4 and 6 each emit an independent charged child group with a replayed ECPP root; the remaining even tail pays the owner-only minimum at exponent at least 8. The full [verifier](VerifyOrigin21Layer.py) reads the [prime certificate ledger](Origin21Factors.json), not the discovery factorizer.
- **Exponent 17:** both orders have gcd 6 with length 18, so using the zero-return bound for every class would miss cases. The [verifier](VerifyOrigin17Layer.py) combines the frozen uniform Nielsen bound, exact return caps, complete simple-root Hensel lifts and CRT with the ban conditions. Both zero and positive valuation classes are exhaustively represented. There are 1,441 bases; flow counts are 1,173 `(0,0)`, 253 `(1,0)`, 8 `(2,0)`, 1 `(3,0)`, and 6 `(0,1)`. The largest admitted base is 10,924,621. Use the [exact root ledger](Origin17Factors.json) to pay only sources outside the fixed ordinary rows and both rough blocks. The price uses the genuine reduced return in both dimensions.

The affine ECPP and recursive Pocklington replays are deterministic; skip discovery tools entirely. The net-price implementation terminates once even its maximum possible supply offset cannot beat the current minimum. This is an exact monotone stop, not a finite heuristic truncation. These checks strengthen the origin-only cap to `α≤13`; the linear Euler grid and both axes are unaffected.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin21Layer.py
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin17Layer.py
```
