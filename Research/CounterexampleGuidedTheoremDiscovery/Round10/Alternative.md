# Alternative singleton `(13,4)`: five further exact second cells in first fiber 150

For canonical `13^4 || N`, `19,7,11,31 ∤ N`, odd perfect `N≤10^2400`, fix `v30941=150` and let `h=v498301(N)`. After the [Round 9 closure of h42](../Round9/Alternative.md), eight exact second values remained. This packet excludes **five entire second cells** `h ∈ {6,16,22,28,46}`. The remaining exact second values are `{4,30,36}`, so second coverage is **24/27**. Whole-first coverage stays **74/122**, and the singleton `P13_I00002` remains open. The separate canonical root-seven work is neither assumed nor counted.

| h | Exact proof scope | Certified lower-bound floor | Roots / owners / ECPP subjects |
|---:|---|---:|---:|
| 6 | [Whole second cell](AlternativeProofh6.json) | 2404 | 4 / 48 / 6 |
| 16 | [Last residual leaf](AlternativeProofsixteen.json) after the two inherited forced splits | 2411 | 2 / 0 / 1 |
| 22 | [Whole second cell](AlternativeProofh22.json) | 2404 | 4 / 3 / 1 |
| 28 | [Whole second cell](AlternativeProofh28.json) | 2404 | 3 / 142 / 21 |
| 46 | [Whole second cell](AlternativeProofh46.json) | 2401 | 1 / 176 / 29 |

For h16 the former third pivot `18132126970886254222432971875539168655328508228949351` has only height 2 outstanding. Under it the former fourth pivot `6238738000693961756401718337214853` also has only height 2 outstanding, after exact replay of the previous siblings. The new exact leaf uses two certified divisors of the first pivot's square output, `198596701` and `1521623432695151680699899183298264816388531095364734871515943741469492205075960459`. Both are named only after checking actual divisibility in the canonical state; the anonymous cofactor structure is not used.

The [standard-library replay](AlternativeReplay.py) reconstructs the frozen first-fiber and h16 child domains, checks the original-compulsory and added-prime identities and unique owner links, and compares two independent integer lower bounds with strict `>10^2400`. It cold replays the full prior chain by default; `--scoped` uses the frozen previous receipt, then checks all newly accepted leaves. Every supplied proof must match exactly one open predecessor scope and cannot be used twice. No open shard or key ledger is modified.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round10/AlternativeReplay.py
```

Discovery uses bounded local ECM to propose factors of exact cyclotomic blocks and expands the currently weakest valuation in the forest. No candidate label enters acceptance without deterministic 64-bit or offline ECPP verification. Initial bounded attempts at the three remaining second values `4,30,36` reached floors `2273,2070,2162`; these are diagnostics, not exclusions.
