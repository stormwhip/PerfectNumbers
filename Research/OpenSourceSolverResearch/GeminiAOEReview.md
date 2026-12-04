# Gemini AOE report: preliminary review (2026-12-04)

Scope: research triage only; no new exclusions or ledger changes. The report was supplied as `perfectnumbers_aoe_literature_and_strategy.md` and cites baseline `aea258fc758929896ef5305cc2eacf5fca03d5a2`. Numerical experiments in the report have not been independently replayed here.

## Caution: cyclotomic atom congruence

The report's Proposition 1A asserts `r ≡ 1 mod 2d` for arbitrary indices with `d=lcm(d_i)`. That does not follow when d is even. Concrete arithmetic: `Phi_2(5)=6`; after removing 2, A=K=3 with d=2, and 3 is not 1 mod 4. The safe general modulus is `lcm(2,d)`; it equals 2d when d is odd. The Jacobi condition for an odd represented index remains a separate condition to prove with exact provenance. No universal 2^m speedup follows without independence and distribution checks.

## Cross-key guard: checked arithmetic only

For the five root-19 exponents 2,8,14,20,32, 3 divides e+1 and Phi_3(19)=381=3*127, so the shared conditions include 19^2, 3^2, 127^2 dividing N (3 and 127 are 3 mod 4). Exact multiplication gives I(19^2)I(3^2)I(127^2)=70447/45847 and multiplication by I(5)I(7^2) yields 1268046/591185>2. Hence the guarded support combination 5|N and 7|N is contradictory in this family. Its marginal pruning value and novelty relative to existing code remain unmeasured.

## Targeted opportunities

* In ordered child 47 of (3,12):B, 37 is forbidden and sigma(47^2)=2257=37*61; hence the exact exponent a on 47 must avoid 3 | (a+1). Integrate only with complete exponent coverage and the precise ordered bans.
* Test the report's exterior Euler/emitter bound only on its exact conditional scope; certify roughness, non-square status, disjoint support and strict integer inequalities. These are conditional windows, not global key closure.
* Audit the signed dual and multi-hop transfer with explicit accounting for every receiver and Euler role; prove admissible tails independently. Shared guard claims require independent proof from the declared guard alone, not a source-key exact exponent.

The report's claimed six-key numerical bounds, timings, 12-guard inventory, CHGN automation and speedups remain unverified. Do not alter frontier or dashboard counts on this basis. The (19,18) worktree and ongoing proof are outside the scope of this note.
