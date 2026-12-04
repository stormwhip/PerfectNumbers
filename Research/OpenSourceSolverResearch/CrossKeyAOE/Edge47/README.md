# `(3,12):B` / ordered child 47 — partial exact replay

## 作用域

Only the V22 Road B state at `N <= 10^2400` with exact rows `3^12`, `398581^108`, `797161^1`, mandatory 47, and bans `{5,7,11,13,17,19,23,29,31,37,41,43}`. The exponent of 47 is positive and even because the Euler row is already fixed. The V22 ordered partition is replayed (directed integer margin `70296021225193080`); no conclusion concerns the other children, entire B road, any key or shard, or `(19,18)`.

## 结论

- The size/forced-divisor bound is `a <= 704`, agreeing with enumeration by the V22 split routine. All 352 even exponents are enumerated and their `sigma(47^a)` tested directly. In particular `sigma(47^2)=37*61`; more generally `47 mod 37` has order 3, so `37 | sigma(47^a)` iff `3 | a+1`. This rejects 118 exponents. In total 198 exponents violate one or more bans or the saturated 797161 constraint, leaving 154. No legally retained 47 row contributes any valuation to the remaining exact 398581 or 3 deficits.
- The V22 bounded Hensel census is rerun; its retained out-of-horizon set is `{159738511301}`. This row remains in the signed optimization, and all unretained rows above the horizon have nonpositive score for `mu >= 1211, eta <= 0`. There is no assumption that bases/factors stop at the horizon.
- Explicitly fixing the mandatory 47 exponent in the gain bound yields positive integer margins for 86/154 legal rows without edge charges, 138/154 with one hop, and 151/154 using two hops and the overlapping-receiver bound. Thus 349 of 352 even exponents are excluded. No positive margin is claimed at the three remaining exponents.

## 证书路径 / 复验命令

[Replay.py](<Replay.py>) checks the frozen [Certificate.json](<Certificate.json>) by recomputing the directed `(margin, mu, eta)` witnesses, without searching the discovery grid. It checks the final report against the certificate even without `--full`. Run from repository root, with assertions enabled, one Python process and no external packages:

```powershell
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py
python -I -S -B Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py --full
```

To compare all regenerated integers to the frozen JSON without writing files (PowerShell):

```powershell
python -B Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py --full | python -B -c "import json,sys; assert json.load(sys.stdin)==json.load(open('Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Certificate.json',encoding='utf-8-sig')); print('certificate match')"
```

Replay trusts exact integer divisibility and V22 directed logs, plus the imported V22 RoadB partition and RoadBChildren Hensel census. Below the horizon, non-explicit rows are compressed only within equal signed-valuation classes; this removes potential edge costs rather than asserting unproved factors. A unique first receiver is charged a lower bound on its first feasible even height, a shared receiver only a linear valuation price. A distinct grandchild is reserved globally, excluded from first receivers and scored rows; the second-hop charge is capped at the cost of adding two powers to the first receiver. In the fixed-47 split, a factor receiver already appearing in the optional menu is not charged twice: only explicit heights below the known valuation are removed; compressed classes and the zero relaxation are retained.

Extra divisors for the 47 row were discovered with local SymPy `factorint(..., limit=300000)` on the original residuals, but every extra divisor used by the replay is verified with deterministic uint64 primality and exact division before use. No unproved large cofactor or external review estimate enters the certificate. Discovery over the final parameter grid took about 16.9 CPU s; checking only the frozen witnesses took about 12.2 CPU s on the session host; the stock exploratory grid ran single-threaded in the initial ~30 CPU s tranche, with separate bounded follow-ups authorized by the lead. No paid API, commit, or push.

## 未解决项

| `a` | Largest scanned two-hop integer margin | `(mu, eta)` |
|---:|---:|---:|
| 18 | −217769046748525584 | `(2000, 0)` |
| 30 | −33781257357955024 | `(2000, 0)` |
| 42 | −8576944892429104 | `(2000, 0)` |

These are failures of the tested directed inequalities, not assignments satisfying the original constraints. The targeted command `python -B Research/OpenSourceSolverResearch/CrossKeyAOE/Edge47/Replay.py --probe42` rechecks the frozen `a=42` baseline and evaluates 156 new pairs (`mu=2025,2050,…,3300`; `eta=0,-25000000,-75000000`). The best new margin was `−11040661259215879` at `(2025,0)`, worse than baseline. This follow-up used 13.3 CPU seconds and did not change the certificate or extend factoring. A finer search below 2000 or conditional receiver-height splits remain untested. The reported Gemini “~255 digits” estimate is not independently verified and is not used here.
