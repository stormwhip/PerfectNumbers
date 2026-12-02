# A stricter exterior cutoff using two pinned roughness floors

The canonical `(31,268),3229^102`, `N≤10^2400` fiber has **`q<10^565`**. This supersedes the [`10^569` medium-owner endpoint](MediumProof.md). There is no new roughness scan or billion-pair join.

The [A-only receipt](Budget75Q572.json) supplies `R_A=7,900,000,000,000`, pinned by LF SHA-256 `75b6bef03e46ccee45c5a778ac907a01054bee28127f15c928026342fa2b3916`. The [both-block receipt](Budget75Q573Both.json) independently proves `R_A,R_C≥5,000,000,000,000`, pinned by `3fbed848102304193438c102e04d936d6d090691e411d77df44c33068c6ce1b5`. The prime-division counts for those exact floors are 1,013,173,907 for A-only and 646,176,364 / 1,697,759,404 for both blocks. The integrated checker checks both pins, floor metadata and count tuples; these published historical receipts are premises, not new executions of the divisions.

The strictly disjoint medium cap is now `U=4,999,999,999,999`, permitting certified exact factors `502628805631 | σ(89^6)` and `2832010628261 | σ(1297^4)`. Every input base charged is distinct from the block support, `q`, the fixed primes, the internal emitter, and the rough completion. The complete [hint list](DeepMediumFactors.json) is checked up front for primality, exact divisibility and coprimality to both A and C; the small-mass DFS sums the exact valuations before rounding. It contradicts `M_U≤10^100` at 480,071 nodes, with largest free prime 291,173 and at most ten selected owners. A finite free-prime cutoff cannot omit a productive medium branch: the complete abundance tail must already be insufficient.

The C supplier census is verified empty at the **original** `10^11+1` floor. The A supplier census uses `7.9·10^12`. All retained squarefree and square completion windows are replayed (10 total), with no non-square odd fallback. The 10-bin [frozen exact receipt](Budget100Q565Medium.json) records the chosen direction and exact inclusive window for every bin. Largest join `(269,4,1)` uses 76,863,538 primary pairs; 76 survivors are nondivisors. All exact windows close; total cold replay took 160.3 seconds. This exterior cutoff does not close an axis or a root by itself.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/DeepMediumCutoff.py --budget 100 --compare Research/ExactPricing2400/LinearPilot/Budget100Q565Medium.json
```
