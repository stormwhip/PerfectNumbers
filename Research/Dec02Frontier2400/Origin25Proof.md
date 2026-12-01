# `(31,268)` origin: eliminate Euler exponent 25

Following the [complete exponent-29 exclusion](Origin33And29Proof.md), only exponent 25 needs to be eliminated for an origin cap of 21. On the origin, neither 31 nor 3229 divides `q+1`. At exponent 25, `gcd(26,30)=gcd(26,3228)=2`, and neither target divides 26, so the exact Euler return to both targets vanishes. The same reserve and 39/20 supply bound are then an increasing function of `q` and strictly exclude every `q≥34,741`. There are 1,267 candidates before inherited restrictions: 54 from the pinned small-base table and 1,213 after exhaustive arithmetic for `q>1000`. The [small-base replay](VerifyOriginCap.py) independently removes `q=17,29` from this exponent.

The [exact ledger](Origin25Factors.json) contains ordinary output roots for the remaining 1,265 bases. Roots below `2^64` are checked by deterministic Miller–Rabin; higher roots have recursive Pocklington witnesses. A factor need not be uniquely identified or the entire geometric sum factored: the verifier requires exact divisibility, certified primality and disjoint support with every fixed row. The single tight small base `q=5` uses two independently partitioned owners. If an owner exponent is 2 it emits the recorded child group; otherwise its own exponent-4-or-more net price suffices. No root is paid twice. All comparisons are strict power-60 integer inequalities. The origin's remaining highest possible exponent is **21**, not a whole-origin closure.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin25Layer.py
```
