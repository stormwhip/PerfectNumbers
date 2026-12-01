# Stage 2 artifacts

- [Proof and scope](Proof.md), [independent verifier](VerifyStage2.py), and [negative checks](CheckNegativeStage2.py).
- [Complete f52](F52Complete.json) and [its independent stdlib replay](F52CompleteReplay.json) (mandatory for the seventh closed fiber).
- [Ten secondary domains receipt](Stage2Replay.json), with inputs [18](F18Split0.json), [22](F22Split0.json), [24](F24Split0.json), [28](F28Split0.json), [36](F36Split0.json), [42](F42Split0.json), [46](F46Split0.json), [52](F52Split0.json), [58](F58Split0.json), and [70](F70Split0.json).
- [Complete f28](F28Complete.json) and [isolated replay](F28CompleteReplay.json): a compulsory nested axis is complete, with exact minima at the five formerly open leaves all at least 2408.
- [Complete f36](F36Complete.json) and [isolated replay](F36CompleteReplay.json): three further retained-root grafts give floors 2415, 2423 and 2473. The Stage 2 union leaves 28 first fibers.
- [Complete f30](F30Complete.json) and [isolated replay](F30CompleteReplay.json): eight exact values eliminated, including a strict floor-2400 branch.
- [Complete f82](F82Complete.json) ([isolated replay](F82CompleteReplay.json)) and [complete f112](F112Complete.json) ([isolated replay](F112CompleteReplay.json)): 12 and 9 exact branches, respectively. The cumulative ledger has 19 open fibers; see the [residual and restart notes](EndgameNotes.md).
- [Complete f136](F136Complete.json) and [isolated replay](F136CompleteReplay.json): the tight exponent-4 branch reuses a compact cross-state donor with 14,064 disjoint edges and floor 2429. The full union leaves 22 first fibers.
- [Complete f162](F162Complete.json) and [isolated replay](F162CompleteReplay.json): eight local grafts exhaust the exact axis. The tight exponent-1 case uses 176 edges and has floor 2401. The cumulative ledger retains 23 first fibers.
- [Complete f156](F156Complete.json) and [isolated replay](F156CompleteReplay.json): eight exact graft prices plus one abundance contradiction exhaust the nine-value pivot; 24 first fibers remain.
- [Complete f40](F40Complete.json) and [isolated replay](F40CompleteReplay.json): four exact exponents of a 158-digit root close from local grafts, including a strict comparison at decimal floor 2400. The full union leaves 25 fibers.
- [Complete f42](F42Complete.json) and [isolated replay](F42CompleteReplay.json): at the remaining exterior exponent 4, a certified 56-digit inner pivot has the complete domain `{4,6,10,12}`. All four exact branches close; 26 first fibers remain in the union.
- [Complete f46](F46Complete.json) and [isolated replay](F46CompleteReplay.json): four further grafts close the exact pivot domain at floors 2407, 2444, 2426 and 2421; 27 fibers remain in the cumulative union.
- [Complete f58](F58Complete.json) and [isolated replay](F58CompleteReplay.json): grafted prices at its three formerly open exponents reach 2509, 2485 and 2454. Together with the separate full certificates below, 29 first fibers remain.
- [Complete f70](F70Complete.json) and [independent stdlib replay](F70CompleteReplay.json): retained-root grafts price the exact exponents 1 and 4 at floors 2446 and 2409; inherited auxiliary pricing handles 6 and 9. The full Stage 2 union leaves 31 first fibers.
- [Complete f150 delivery](F150DeliveryPlan.md), [compressed certificate](F150Complete.json.gz), and [one-shot stdlib receipt](F150CompleteReplay.json). Both strict branches close; the union with f52 leaves 33 first fibers.
- [Three f150 axes receipt](Stage2F150Replay.json), with inputs [has-3 s²](F150Depth3Split0.json), [no-3 x¹](F150Depth3Split1.json), [no-3 x¹s²](F150Depth4Split0.json).
- [Deeper f150 axes receipt](Deep150Replay.json), for [r⁴](Deep150r4.json), [s¹²](Deep150s12.json).
- [Deeper f28 axis receipt](Deep28Replay.json), for [q⁴](Deep28.json).
- Small-end [f2 receipt](SmallF2BoundaryReplay.json) and [six-cell certificate](SmallF2Boundary.json), [f4 receipt](SmallF4MinimalReplay.json) and [three-edge certificate](SmallF4Minimal.json).
- Independently sealed `f150`, no-3 `x¹s¹²` [certificate](Tights12.json) and [receipt](TightS12Replay.json).
- `f102` [three-edge graft certificate](F102Graft14.json) and [cold replay](F102Graft14Replay.json): the strict `k=14` leaf reaches floor 2465. With the existing `k=16` leaf, the exact axis retains `k∈{2,4,6,10,12}`. This is superseded for coverage by the [complete f102 graft proof](F102Transfer.md), [full packet](F102Transfer6.json), and [cold receipt](F102CompleteReplay.json): 7/7 exponents excluded, leaving 32 first fibers in the union with f52 and f150.

For publication, copy the verifier adjacent to the public `Stage2` certificates under `Research/Key11x6/Stage2`, preserving `Research/Key11x6/Verify.py` one level above. Pass `--repo` pointing at the repository checkout. Only publish objects with completed receipts; this working directory can also contain scouting or pending-cold variants. Do not add nested scope counts to parent-level wins.
