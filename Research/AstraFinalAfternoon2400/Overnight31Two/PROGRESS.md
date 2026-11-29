# Overnight31Two — progress log

Task: close exact key (31,2), pivot 331, 12 residual first fibers
`{4,6,130,150,172,178,192,222,240,250,280,282}` of shard P31_I00000.

## Checkpoint 1 (2026-11-28 23:10)

Established arithmetic facts (discovery only, all re-derivable from the frozen row):

* For every residual `h`, `h+1` is prime and `D = 3 * Phi_{h+1}(331)`; the huge
  cofactor (317-711 digits) is BPSW-composite and has no factor <= 4*10^5
  (trial division).  Therefore the only certifiable roots are the small factors
  of `D` found by factoring.
* Certifiable roots `< 2^64`:
  * h=4: 3, 5, 37861, 63601 (D fully factored)
  * h=6: 3, 2180921, 604842197 (D fully factored)
  * h=130: 3, 263, 5503, 77291
  * h=172: 3, 9343, 25951
  * h=178: 3, 359
  * h=282: 3 only
  * h=150,192,222,240,250,280: 3 only
* Cap analysis with the frozen forest DP and head <= 1024 (hard limit in
  Compose.validate_forest): the *tail* term alone caps `node(3,1)` at
  `3^(1+2*1024) = 3^2049 ~ 10^978`.  Hence rows whose `X*D` is below
  `~10^1422` cannot be closed with root 3 alone:
  * h=282: `X*D ~ 10^1424.6`, marginal headroom (`X*D*3^2048 > B`), the only
    residual for which root 3 alone is not immediately excluded.
  * all other residuals need extra roots.

## Key enabling asset: harvested evidence

`HarvestECPP.py` scanned every `*.json.gz`/`*.json` under `Research/` and
collected **253,930 distinct ECPP-certified subject integers** (19-1462 digits)
in `ecpp_harvest.json`.

`HarvestForests.py` collected **248,427 preserved sigma-chain forests**
(647,890 distinct primes) in `forest_harvest.json`.  A preserved tree is
row-independent: its edges are sigma-divisibility facts, so its induced
subforest can be re-rooted at any compulsory prime of the target row.

## Findings

* Our small roots do occur inside the preserved trees:
  e.g. for h=4 the best single preserved tree covering `{3,5,37861,63601}`
  evaluates to a **955-digit** lower bound (need > 2400), 12414 covering trees
  exist.  Blind union of subtrees *lowers* the bound (the DP stripping pool is
  global and non-monotone), so selection must be re-evaluated.
* Naive greedy small-prime inflators (Factorint-based) stall around 126 digits
  because `sigma(z,f)` for the first un-inflatable candidate (a large prime
  `f+1`) has no certifiable prime factor; failure is recorded, not hidden.

## Open

* Build trees candidate-by-candidate using the harvested ECPP prime database:
  for a node `z` and candidate `f`, scan the 253,930 certified primes for
  `q | sigma(z,f)` (one modular power each), keep all of them plus the
  `< 2^64` factors found by trial division, recurse.  This reconstructs a
  strictly richer child set than any single preserved tree.
* Verify any sealed packet with `ForestVerify.py` and the independent
  `Audit/Check31Forest.py` under `python -I -S -B -X int_max_str_digits=0`.

## Final checkpoint (2026-11-29 03:05) — NO-GO

* 0 of the 12 residual first fibers certified. Nothing sealed. `(31,2)` / `P31_I00000` open.
* Final acceptance-recurrence bounds (saved owner sets, both recurrences agree):
  4:1589, 6:2042, 130:1972, 150:2040, 172:2334, 178:1796, 222:1466, 240:1458,
  250:1850, 280:2128, 282:2059; h=192 structural cap ~10^978 with root 3 only.
* Discovery-side bests reached (not retained): 172:2334 (gap 66), 280:2237 (gap 163),
  6:2122, 282:2069.
* Positive assets: live Ochem bank access (own C++ qbank), 253,930 harvested sealed ECPP
  subjects, 248,427 preserved sigma forests, and a WORKING ECPP/AGK generator
  (`EcppGen.py`) with 104 new chains generated and verified by the frozen `pc.level`
  (subjects up to 109 digits; 450-bit and 142-digit cases demonstrated).
* Full detail: REPORT.md; tables: ResidualTable.json, Obstruction.json.
* Pipeline proof: re-sealed accepted first 16 packet verifies with ForestVerify.py and
  Audit/Check31Forest.py, both exit 0 (floors 2411).
