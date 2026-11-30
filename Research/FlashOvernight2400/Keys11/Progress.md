# Progress — keys-11 (root 11: (11,4),(11,6),(11,16),(11,18),(11,48))

Write scope: `Research/FlashOvernight2400/Keys11/` only. No commit. Frozen files read-only.

## Timeline

| time | step | result |
|---|---|---|
| 21:33 | read BRIEF/Checkpoint, mapped frozen evidence | frozen base 4793cb5a; branch research/flash-overnight-2400 |
| 21:36 | reproduced `Heads1148.py` | (11,48) residual second-layer cells: 15 (v_t=12) + 20 (v_t=16) = 35; base floors 1828/2022 |
| 21:39 | derived exact first-pivot domains for the five keys | (11,4) 211/683, (11,6) 98/514, (11,16) 47/143, (11,18) 37/127, (11,48) 19/90 |
| 21:44 | full second-layer domain at (11,48) | v_t=12: 43 values, tail 174; v_t=16: 76 values, tail 348 (119 h-cells) |
| 21:48 | merged Slim donor-pool re-rooting, 35 cells (single forest) | 18/35 closed by one forest (`assess48d.json`) |
| 21:52 | growth driver (`Grow48.py`): factor witness residuals + bank/ECPP donor children | first closure 16:10 floor 2393 -> 2464 |
| 22:03 | growth pass 1 (17 open cells, 25 rounds) | 9 further closures -> 27/35 |
| 22:12 | growth pass 2 (8 open cells, 50 rounds) | 4 further closures -> 31/35; near misses 12:10 (2403), 12:16 (2402), 16:4 (2400) |
| 22:20 | growth pass 3 with deep donor harvest (33,693 node scan) + resume | running; residual so far 12:2, 12:4, 12:6, 16:2 |
| 22:25 | certificate generation + dual-recurrence replay (`GenCerts48.py`) | running |
| 22:30 | `Verify11.py` self-contained offline verifier | domains + 107 frozen leaf forests replay in 3.4 s; cell/aux/inherited shards |

## Findings

* The residual 35 cells of `Heads1148.json` are **not** a hard obstruction: re-rooting the
  existing Slim forests at the three-row state `[(11,48),(t,f),(r,h)]` already closes 18 of
  them, and witness growth closes 13 more.
* Two error sources found and corrected before certification:
  1. `prod(dict)` iterates keys — the auxiliary `v0` must use `prod(vs.values())`;
  2. Pocklington replay must use the early-exit form (`F > sqrt(n)` with descending factors),
     matching the frozen verifier; the full-factorisation form fails on `r4`'s unfactored factor.
* Remaining 4 cells need +39..227 decimal digits; growth is still adding ~10–30 digits per round.

## Artefacts

* `Assess48.py`, `Assess48b.py`, `Cell48.py`, `Cell48b.py` — residual/second-layer assessment.
* `Grow48.py`, `Grow48b.py`, `GrowBatch*.py` — witness growth (discovery only, sympy/factordb bank).
* `PoolBuild.py`, `pool11.json.gz` — donor edge pool from frozen root-11 forest packs.
* `GenCerts48.py`, `RegAux.py`, `GenMeta.py` — certificate packet generation.
* `Verify11.py` — acceptance verifier (offline stdlib; frozen verifiers executed as subprocesses
  for the inherited packets).
* `certs/`, `Residual.json`, `Summary.json`, `Proof.md`.
