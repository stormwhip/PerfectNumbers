# Continuation checkpoint · P19_I00009

Repository worktree: `E:\PerfectNumbers\.agents\worktrees\research-p19-i00009`, branch `research-p19-i00009`. Frozen upstream `52f4c867ea2f031a85ccdab2b93a0feec6c8c0b0`. The parent checkout had existing `(11,6)` changes; do not switch/reset it. No remote write or shard-ledger entry until all 53 original second cells are excluded.

## Resume order

1. Run the default [checkpoint verifier](Verify.py) with assertions enabled; compare [exact coverage](Coverage.json). Use WSL `--cold-h48` when regenerating the independent 127-coordinate side frontier. The optional `--cold-baseline` repeats long inherited evidence; see [independent baseline audit](G/Report.md).
2. A works in local branch `p19-a-h6`. Existing [exact seeds](A/Scope.py) and the [cold native grafts](A/Replay.py) have no dependence on the local ECM cache. The current proofs are separate from unsuccessful/unfinished artifacts under its `Work/`.
3. F works in `p19-f-transfer`. For anchor 16 and each secondary exponent, use the authenticated `[2,4,6,8,10]` ordinary-exponent split in [the stock complement](A/I10Stock.json.gz): the independently verified stock descendants are 2/4/8/10, and the 6 branch needs a separate explicit proof. Do not count the parent before both sides pass.
4. D owns the exterior linear pricing for the hardest x16 / i6 descendants. For f18/h48 the [finite receipt](C/Exterior48FiniteReceipt.json) is the exact projection after the 23 complete short-window cuts; no formal credit for unfinished long-window computations. If further wide scans are contemplated, first reuse known factor-chain donors and exact emitter constraints rather than just extending a per-candidate sieve by orders of magnitude.
5. B has stopped its bounded pass. For h78 the [high-owner packet](B/Packets/H78OwnersHigh.json) and [prefix replay](B/Prefix.py) expose 16 exact open prefixes after proving `v854308671269≤12`. Use [individual price deadlines](B/Search.py) or split on another forced owner before redoing the uniform tail search. The [h38 resumed parent](B/Packets/H38Resume.v22.gz) is frozen, with SHA and guards in [the B report](B/README.md); E works on matched verified cache grafts against exactly that parent.

The open frontier consists of proof obligations, not candidate integers. Never aggregate closed/open leaf counts from inequivalent trees. Keep new claims conditional until independently replayed with an explicit seed, no assumed bans, exact coverage, and a strict integer comparison.
