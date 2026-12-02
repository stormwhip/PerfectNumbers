# Reusing exact searches on the remaining frontier

The verified unit is an exact branch, full first fiber, or separately specified integer window. A result at one level never implicitly closes its parent. Start from the [frontier index](Readme.md) and the frozen inputs named there. Use the [cross-key union](../CrossKeys2400/Proof.md) and the [(11,6) residual list](../Key11x6/Stage2/EndgameNotes.md) to avoid rerunning already closed branches.

## Dense forest cases

1. Rebuild the target's exact forced roots and retain its current certified forest. Start with the weakest exact witness, not with the globally largest nominal donor gain.
2. Try adding a single owner not already charged in that witness. Prove each new emitted root and verify it divides the precise divisor sum. The same owner can be tried at different exact exponents, but only one exact-exponent alternative applies on any path.
3. Recompute the support states and integer recurrences on the **whole** resulting forest. Never transfer a donor's target-specific support mask, claimed gain, or rounded floor. A leaf reported as 2400 is usable only if its strict integer comparison passes. A stalled run with open children is not an exclusion.
4. If an outer pivot remains too weak, split a carried forced root and enumerate all affordable exponents; cover the tail with a monotone lower bound. Where two pivots have separate witnesses, certify the full Cartesian residual, as in the [join example](../CrossKeys2400/ReplayFull24x11x18.json).

For example, `(11,6):f=112` closed its last case only after 158 local graft rounds; `(11,18):f=5` closed its last case without factoring the two opaque large cofactors, by recursing through smaller certified roots. This is evidence to continue a steadily improving witness, not a claim that the procedure always terminates successfully. [Model comparisons](LearningStudy.md) support keeping deterministic merge-growth and large-admissible-root ranking as the default under equal CPU caps.

## Euler and rough-block cases

- Distinguish the coordinate valuations of `q+1` from the actual supply in `σ(q^α)`. Use order, LTE and complete Hensel lifts to build the latter. Check internal membership before charging full Euler mass; using the internal-safe exponent in the monotone tail gives a short finite interval where needed. The [two-axis proof](AxisNineProof.md) demonstrates both steps, including a nonzero crossed return on a zero coordinate.
- Use an ordinary premium to cut the search window, then *replace* it by explicit root costs, not their product. If using the improved supply bank, reject any explicitly charged root from its rebated bundles. Certify each charged prime with deterministic small primality, Pocklington or ECPP, independently of the discovery factorizer.
- When the source may overlap a factored multiplier, split disjoint and shared cases before pricing. The [root-19 prescreen](NineteenDomains/Q12OutsidePrescreenProof.md) rejects only if the cheap necessary inequality fails for the disjoint case **and for every** feasible shared owner. Fermat rejects composites but does not certify its survivors.

## Next high-value targets

- `(11,18)` has four first fibers left. The partial receipts already reduce `f=8` to two subcases and `f=30` to six; `f=1,2` are separate obligations.
- `(11,6):f=24` has one unclosed branch, with the latest search still below the threshold. Resume from the exact certified six other branches; do not treat the search checkpoint as a certificate for the seventh.
- `(31,268)` has only `α=1,5`; exponent five survives only at the origin. Split that origin by actual return before running a new census; the zero-return interval is `10^7<q≤10^8`, not a bound on the positive-return classes. The hard next `q` cutoff window and the linear grid are separate from this exponent-five work.
