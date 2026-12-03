# Recursive exact splits of the remaining Novel children

The [cold checker](Check.py) independently verifies the relevant [Novel split records](../Novel/FinalReceipt.json) and rejects overlaps with their accepted exact children. It regenerates every new exact split domain and bare monotone tail using the fixed prefix (`7^24 || N`, `19 ∤ N`, `N ≤ 10^2400`). Nested splits must exhaust all live descendants before they can count as closed. Every forest uses both integer recurrences, which must agree at an integer strictly greater than `10^2400`; displayed decimal floors are diagnostic only.

| First value | Previously open second value | New result |
|---:|---:|---|
| 78 | 2 | [Complete](Third78-2.json): 14 exact forest leaves |
| 72 | 4 | [Partial](Third72-4.json): 10 of 11 third-pivot values |
| 72 | 6 | [Complete](Third72-6.json): all eight third-pivot values, 34 exact forest leaves |
| 66 | 2 | Untouched; the prior control had a lower floor and was not repeated |

For `f=78`, split first on forced `33966141799`, with exact exponent domain `{2,4,6,8,10,12}` and bare tail 26. Its exponent 6 splits on `10073519`, with domain `{2,4,6,10}` and tail 22. The deeper exponent 6 splits on `2801`, with all exact values `{1,2,4,6,8,9}` and tail 20 closed. This is the only previously open second child of `f=78`; its 16 siblings are still certified by the immutable [Novel packet](../Novel/Split78.json). This moves cumulative coverage to **19/43**, with **24 first fibers open**. There is no whole-key or shard claim.

For `f=72`, the second value 6 is completely closed: the stubborn branch follows `v_2105593313=6`, `v_2551=2`, then `v_211=2`, where all seven exact `2801` descendants have strict forest bounds. The second value 4 remains partial. Its verified packet leaves `v_2105593313=6`; a discovery-only deeper path successively leaves `v_2551=2`, `v_251=2`, and `v_1471=2` (best observed floor 2369). The deeper unverified candidates are not credited. Prior single-forest growth was not rerun; the new method fixes previously unfixed exponents and reconstructs their separate domains.

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Residual/Check.py
python -I -S -B Research/Dec04Frontier2400/Root724/Residual/Tests.py -v
```

The [receipt](Receipt.json) records the exact domain/tail at each step, integer-bound floors, packet hashes, and zero shard claims. [Probe.py](Probe.py) and [Assemble.py](Assemble.py) are discovery-only utilities; the replay requires neither factoring software nor discovery work files.
