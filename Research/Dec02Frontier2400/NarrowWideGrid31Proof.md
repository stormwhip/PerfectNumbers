# Fifty-one further exact double-positive windows at `q<10^582`

Use the [strict `10^582` result](Scaled31Factor1Proof.md) before scanning the next band. For each complete coordinate `(i,j)` the equality is `q=2·31^i·3229^j·k−1` with odd positive `k` and `gcd(k,7·11·19·31·3229)=1`. The [verifier](VerifyNarrowWideGrid.py) reconstructs all 30 coordinates whose upper windows at `10^583` were in the half-index interval `[350000,2500000)`. It checks disjointness from the 66 earlier [wide coordinates](Wider583Coverage.json) and from the short windows at `10^582`: each coordinate still has a candidate index 4001 within the new cutoff.

After removing candidates via actual small divisors or an exact base-2 Fermat contradiction, every survivor is rejected by the frozen all-order supplier predicate. A Fermat pass is not treated as primality. The [receipt](NarrowWideGrid31.json) records every coordinate, endpoint and survivor count. The second band reduces the two-sided positive residual from **23,981 to 23,951**. The third band `[2500000,10000000)` adds 21 mutually disjoint complete coordinates; its [separate receipt](NarrowWideGrid31Third.json) reduces the residual to **23,930**. Axes, origin, key and shard are not closed by these proofs.

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 GridPrefilter31.cpp -lgmp -o /tmp/PNGridPrefilter31
python -I -S -B VerifyNarrowWideGrid.py --scanner /tmp/PNGridPrefilter31 --workers 4
python -I -S -B VerifyNarrowWideGrid.py --band third --scanner /tmp/PNGridPrefilter31 --workers 4
```

Without `--scanner`, the same enumeration runs with standard-library integers. The compiled sieve implements the same exact necessary conditions with a separately built segmented progression bitmap and GMP modular exponentiation; the Python verifier rechecks every surviving progression point with the same frozen order condition in either mode.

At the [stronger `5·10^581` cutoff](Scaled31Factor05Proof.md), the fourth band `[10000000,20000000)` contributes ten additional disjoint complete coordinates, leaving **23,920**. Replay with `--band fourth` using the same compiled scanner; see the [exact fourth-band report](NarrowWideGrid31Fourth.json).

The fifth band `[20000000,40000000)` gives a further nine disjoint coordinates, for **23,911** remaining. Use `--band fifth` and the [fifth-band report](NarrowWideGrid31Fifth.json).

At the proven `2·10^581` cutoff, the sixth band `[40000000,100000000)` excludes fifteen more disjoint coordinates, leaving 23,896. Replay `--band sixth` against the [sixth-band report](NarrowWideGrid31Sixth.json). The [seventh band](NarrowWideGrid31Seventh.json), `[100000000,200000000)`, uses the same cutoff and excludes nine more, leaving 23,887; replay `--band seventh`. At the [strict `13·10^580` cutoff](Scaled31Factor013Proof.md), the [eighth band](NarrowWideGrid31Eighth.json), `[200000000,300000000)`, excludes six more and leaves **23,881**; replay `--band eighth`.
