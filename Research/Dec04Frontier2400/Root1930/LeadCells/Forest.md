# Recursive forced-owner premiums, fixed Euler

This is the [satellite lemma](Satellite.md) iterated through a finite forest. All vertices are certified primes and globally unique, including across generations. No vertex may be fixed; each tree root must divide the actual outside demand `D`. A root of incoming multiplicity `c` starts at its least even height ≥`c`, bounded above by `r^a <= (B//X//D)*r^c`. For every nonroot use **all** even affordable heights `2,4,...` up to `r^a<=B//X`; a tighter lower multiplicity is not needed. Check exact fixed-row valuations from `σ(r^a)` for every retained height.

For each node and each such height, take the named price `u=r^a/m²` at a root, and `max(1,u)` elsewhere, because the worst generic rebate at a nonroot base is already debited globally. Multiply only by child minima for named edges whose child actually divides `σ(r^a)`; minimize over heights. If a forced child has no possible height, discard the parent height. By induction on depth, this is a lower bound for every participating true assignment: dropping untriggered edges pays nothing, roots and descendants are disjoint and no actual vertex is charged twice. Discounts of ordinary nonroots not activated by the selected parent heights were already covered by the generic rebate. Multiply the root minima by `X Y²/loss`. An over-budget result excludes the exact **whole** second cell.

[Verifier](Forest.py) and replayed witnesses: [`f1.h62`](Forest/F1_62.json) reaches floor **2444**; [`f18.h21`](Forest/F18_21.json) reaches floor **2401**. The original exploratory f1 list accidentally included fixed 19 and duplicate root primes among descendants; both independent checkers rejected it. Those vertices are absent from the accepted packet. No search heuristics or selection of cheap heights are part of verification.

```
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/LeadCells/Forest.py
```
