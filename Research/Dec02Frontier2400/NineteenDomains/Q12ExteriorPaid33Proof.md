# Exact outside ordinary-emitter cut at `(a,j)=(33,7)`

Assume `r∤Z` for the ordinary emitter `r^h`, with exterior Euler `π=2·19^a q^j·t−1`, and replay the [trillion roughness proof](<Q12PrimeExtensionProof.md>). From the baseline outside bound and disjoint `Z` parity reserve, the exact monotone Euler upper bound is `t≤12447`, below the smallest possible prime of `Z`. Since `t` is coprime to `19qπ` too and its odd prime factors are ordinary, one must pay the full even completion

```text
T = ∏_{p^e || t} p^{e+(e mod 2)}.
```

If `r∤t`, `r^h` is disjoint from `T`. The strict integer size test uses `X·Z·(R+1)·π·T·ceil(2π/3)`. If instead `r|t`, independently factor this small positive integer `t` completely and enumerate each supported prime `r=p`. Pay `T/p^{e+(e mod 2)}` but not its already bought `p` power twice. Enumerate every even `h≥e+(e mod 2)` with `X·Z·(R+1)·π·(T/p^{e+(e mod 2)})·p^h≤B`; the first failure gives a monotone tail. Each checked value must satisfy `π|σ(p^h)`. In all nine surviving Fermat candidates, neither case is possible. The complete partition for all 5896 t, after oddness and exact valuations, is 5299 exact small-divisor contradictions, 588 Fermat-base-two contradictions, and 9 exhausted disjoint/overlap rows.

```text
python -I -S -B -X int_max_str_digits=0 VerifyQ12ExteriorPaid33.py --repo <frozen-checkout>
```

New files [VerifyQ12ExteriorPaid33.py](<VerifyQ12ExteriorPaid33.py>) and [ProbeExteriorPaid.py](<ProbeExteriorPaid.py>) co-located with prior q^12 helpers including [Q12ExternalPaid.py](<Q12ExternalPaid.py>). Stock Python cold exit 0. Together with the [prior three source-only cuts](<Q12ExteriorTinyProof.md>), the exterior ordinary emitter is eligible in **73** levels: 40 at `j=6` and 33 at `j=7,a=0..32`. The same [exact check at `(32,7)`](VerifyQ12ExteriorPaid32.py) excludes a further outside-only case: 112,029 eligible multipliers, of which 100,548 have an explicit small divisor, 11,270 fail Fermat, and 211 exhaust the overlap/disjoint alternatives. That leaves **72** eligible outside-source levels. **No new unconditional level is excluded**, since an internal emitter has not been excluded in these rows.
