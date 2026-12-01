# Further protected q^12 levels: exact emitter power gap

This is an additive supplement to [Proof.md](<Proof.md>); it excludes **seven additional** `(a,j)` pairs `(31,10),…,(37,10)`. It also proves `(38,10),…,(40,10)` a second way, with no duplicate credit. Union with the earlier abundance check gives precisely 10 excluded of 222 real inherited levels, leaving **212**. No assertion about `q^6` or `q^10` follows by adding their counts to these.

Use the same fixed `X,Z` and the inherited exterior linear Euler prime `π`. For all these levels, with `ell=2*19^a*q^j−1`, the true ordinary emitter `r^h` must have `r|Z` by the independently checked inequality `X*Z*ell*ceil(2ell/3)>10^2400`; an outside source cannot fit. Put `c=v_r(Z)`, `t=r^(h−c)`, `cap=floor(B/(X*Z*ell))`, `W=q^13`, `Y=q^j`, and `H=max(1,W/ell)`. Since `r^c|Z`, `X*Z*π*t|N`, so `t<=cap`.

We use the two exact identities from frozen [balanced-emitter proof](<../../Night2400/B/HardAtomRoute.md#L29-L36>), restated here so the replay boundary is explicit. With `u=(W−1)/r^c`, `w=σ(r^h)/π`, define

```
A0 = u*w*(r−1) − u − r*t
B0 = u*(w+σ(r^(c−1))) − σ(r^(h−c)).
```

Both are multiples of `Y`. For `A0` multiply by `π*r^c` and reduce with `W=0, π=−1 (mod Y)`; since `r` and `π` are prime to `q`, this proves the assertion. The exact identity `r^c B0=W*(w+σ(r^(c−1)))−(π+1)w` proves the other. Neither vanishes: `A0=−W (mod r−1)` and `r−1` is even while `W` is odd; the two terms in `r^c B0` have different `q`-valuations, since the latter's valuation is exactly `j+v_q(w)≤12` by the emitter/linear Euler combined supply capacity, while the former's is at least 13.

Let `H*=max(1,W/π)≤H`. As in the frozen proof, `uw < 3 H* t/2`. The exact expression `A0=((W−1)/π−1)*r*t−u*(1+1/π)` bounds positive `A0` by `H*r*t` and negative magnitude by `(2H+r)t`. Consequently `Y ≤ H(r+2)t ≤ H(r+2)cap`, or `r ≥ ceil(Y/(H cap))−2`. Moreover `uσ(r^(c−1)) < W/(r−1)`, and `σ(r^(h−c)) < 3t/2`. Thus positive `B0 < 3 H t/2+W/(r−1)` and negative magnitude is `<3t/2`. For the tested levels `v=Y−3H cap/2>0`, which excludes the negative sign and forces `r ≤ 1+floor(W/v)`. These closed bounds intentionally permit equality even where the displayed inequalities are strict. Also `r≥1000001` by exactly checked roughness of `Z`.

Now `t=r^k` for a nonnegative integer `k=h−c`. The independently recovered balanced-emitter lower bound on `t` is `t_min=max(1,ceil(Y ell/(max(W,ell)*(q^13/Y+4))))`. For each `k≥0`, a necessary condition is `r_lo^k ≤ cap` and `r_hi^k ≥ t_min`. The verifier starts at 0, increases `k` one at a time until the first failed `r_lo^k≤cap` (a strict monotone tail), and confirms no `k` passes both tests in all ten levels. For the seven new ones `cap` has bit lengths `999,994,990,986,982,977,973`; `r_lo` has `503,512,520,529,537,546,554` bits, `r_hi` has 587 bits, and `t_min` has `915,919,924,928,932,936,941` bits. In particular, `k=0,1` is too small, and `k≥2` is too large. These bit lengths are display only, not used for any conclusion.

## Replay

```text
python -I -S -B -X int_max_str_digits=0 VerifyPower.py --repo <frozen-baseline-checkout>
```

From the repository root, run `python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyPower.py`. Co-located sources: [verifier](VerifyPower.py), [power core](PowerCore.py), [abundance](AbundanceTwelve.py), [frozen adapters](FrozenCore.py), and [levels](PowerLevels.json). The verifier checks the exact inherited/old/new set difference, the independent old abundance test for the three overlaps, the arithmetic bounds and powers for all ten, exactly one power receipt per tested level, and the final 212-element remainder. The earlier history for the 222 levels is `FinalNight2400/TenNext/Verify46.py`, cold-replayed successfully. The supplemental verifier does not silently alter the original `Certificates.json` packet or its 219-level remainder.
