# Round4: f22:g1, exact conditional subset

The [Round3 f22 packet](../Round3/SevenF22.json) covers only `g=2` of the exact second axis `{1,2}`, bare tail 7. Here `g=1` is split using the certified forced prime `7225131033866756329463` into all 15 compatible third heights `{2,4,6,10,12,14,16,18,20,22,24,28,30,32,34}` with strict bare tail 69. All results remain conditional on `(7,24):22:g1` and on the original `N <= 10^2400`, `19 ∤ N` scope. There is no new whole first, key or shard.

The initial supplementary packet covered nine entire third heights `{14,16,20,22,24,28,30,32,34}`. Their independently recomputed strict floors were `2431,2405,2453,2422,2422,2413,2436,2516,2415`, leaving six third heights `{2,4,6,10,12,18}` under `g=1`. It used 304 ECPP subjects, took 133.40 s to package, and 30.75 s of that was cold arithmetic. Its SHA-256 was `25efba86a0045a83c9019437eb09ea6416b32faa44ec5512f0e2181b2519ee93`.

[MidSeven.py](MidSeven.py) ran a 22.55 s zero-factoring rebase of the inherited shared book across the 15 children; eight strict hints appeared already. Four near-threshold children were then selectively grown in 52.41 s total, producing strict `h=16` (2432 search floor in 6.63 s). Other best search floors were `h=2:2122`, `h=4:2344`, `h=6:1870`, `h=10:2022`, `h=12:2114`, `h=18:2370`. An f22:h18 factor graft added six exact-divisibility owner labels at its two nontrivial minimizing witnesses but raised its floor only to 2372; no closure follows. The unverified discovery checkpoints are in [MidSevenTrial.json](MidSevenTrial.json) and [MidSevenFactors.json](MidSevenFactors.json).

For `h=4`, the forced fourth pivot `42953738918781417410819562266217503132006165498722075656019816744163562540677101` has exact exponent domain `{2,4,6,8}`, tail 18. The first targeted 29.26 s pass gave discovery floors `2392,2682,2981,3324` in order. A 13.50 s resume improved only `k=2` to 2395, still not strict. See [MidSevenHeight4.json](MidSevenHeight4.json) for the refinement checkpoint.

The canonical [nested packet](MidSevenNestedPacket.json) and [receipt](MidSevenNestedReceipt.json) preserve the nine whole third heights and verify three fourth leaves at `h=4`: `k={4,6,8}`, with strict floors `2431,2422,2501`. **After union with the Round3 `g=2` packet, exactly six paths are open:** entire heights `h={2,6,10,12,18}` under `g=1`, and the refined `(h,k)=(4,2)`. The new packet alone has seven open paths because it deliberately does not carry Round3 `g=2`. Packing took 181.08 s, including 35.26 s cold replay, and 312 exact-used ECPP chains. The independent two-packet join below reproduced the six paths in 29.14 s. SHA-256: `fe4b40686fbd68d2397e115332ad7cb8112bbbd21208f54f5150447c994d602c`.

```powershell
$r='Research/CounterexampleGuidedTheoremDiscovery/Round3'
$d='Research/CounterexampleGuidedTheoremDiscovery/Round4'
python -B "$d/JoinSeven.py" "$r/SevenF22.json" "$d/MidSevenNestedPacket.json"
```
