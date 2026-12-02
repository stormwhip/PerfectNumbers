# q^12 paid odd linear-Euler multiplier

Under the already replayed `q^12` exterior-linear Euler condition, write `π+1=2·19^a·q^j·t` with positive odd `t` coprime to `19q`. The odd part `19^a q^j t` divides `N`, since `σ(π)=π+1` divides `σ(N)=2N`. The quoted [moving Euler inequality](<Q12ShiftedProof.md>) bounds `t` before using this divisibility. If its complete preliminary upper bound is below the independently replayed rough block threshold `R+1=1,023,003,350,462`, then **`gcd(t,Z)=1`** because every prime factor of `t` is at most `t`; moreover `gcd(t,π)=1` and `gcd(t,X)=1`. Hence the true multiplier has support disjoint from `X`, `Z`, `π`, the internal emitter's prime base and the parity reserve from `Z`. The strengthened cap for a proposed lower bound `t0` is therefore

```text
cap(t0) = floor(B/(X·Z·(2·19^a q^j·t0−1)·(R+1)·t0)).
```

Here every checked emitter type has even incoming multiplicity `c`; the parity reserve from nonsquare `Z/r^c` is valid and disjoint from the emitter excess `r^k`. The proof uses the same exact `A0/B0` bounds with `H=max(1,q^13/(2·19^a q^j·t0−1))` and the same monotonicity. The verifier rebuilds the full necessary `(k,c)` types, checks exact raw and paid cutoff boundaries, and never assumes the raw cap is already below roughness. For each surviving `t`, it uses exact small divisors, a Fermat contradiction, or explicit complete nontrivial roots of `Φ_(h+1)(r)` mod `π`. If `π` were prime and `h+1∈{5,7}`, the `h` displayed distinct nontrivial roots exhaust all such residues by the field polynomial degree bound; `r<π` makes this a finite exact test. Any possible emitter satisfying not only the interval but also `r^c|Z` makes the verifier fail.

## Minimal verification through a=19 (no new compiled code)

```text
python -I -S -B -X int_max_str_digits=0 VerifyQ12Mass.py --repo <frozen-checkout>
```

The new exact multiplier caps at `a=24,23,22,21,20,19` (all `j=10`) are `6,39,249,1573,9910,62420`; the numbers eligible after congruence and exact valuation checks are `0,3,17,107,671,4224`, respectively. Only eight values at `a=19` survive into the explicit root test, and all eight are rejected. This independently reconfirms the published `(23,10),(24,10)` and adds `(19,10)…(22,10)`. After the [trillion prime progression layer](<Q12PrimeExtensionProof.md>), total is **22 excluded and 200 open**. The separately conditional 77 exterior ordinary emitter levels are unchanged. No fibre, key, or shard is closed by this extension.

Minimal new proof files: [VerifyQ12Mass.py](<VerifyQ12Mass.py>) and [Q12MultiplierMass.py](<Q12MultiplierMass.py>). Reuse the published [Q12Shifted.py](<Q12Shifted.py>) helper, the independently replayed trillion roughness tier, and current frozen joint dependencies. Do not need the alternate `VerifyQ12Roots.py` or `VerifyQ12GMP.py` receipt. Wider use of `--min-a` or `--max-a` must only be reported after the requested exact scope has separately passed.
