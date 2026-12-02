# Exact `(19,30): f=2, h=2` factor split

**OPEN.** The [offline checker](Check.py) verifies `σ(Q²)=3·61·U·A·C`, with `U=51097710359200447`, `A=413072548678119968037270164539724036203`, and `C=596140214398776369195170703414090184896176016975670004579057721761514655872387305576569483369`. The complete product and primalities are checked using only the existing [parent registry](../Registry.json) and the native checker. No valuation in `N` is inferred from the valuation in that output.

- Splitting `C` leaves eight heights after exact arithmetic: `{1,2,4,5,6,8,9,10}`. Bounded V22 runs close `{1,5,8,9,10}`. [The partial tree](Partial.tree.gz) verifies 46 closed leaves and three exact residual branches `C={2,4,6}`.
- Splitting `A` only at `C=6` leaves six arithmetic live heights `{2,4,6,8,10,12}`, and bounded search closes four. [The paired tree](Paired.tree.gz) verifies 62 closed leaves and exact residual pairs `(v_C,v_A)={(2,unsplit),(4,unsplit),(6,4),(6,6)}`. It reuses the h8 satellite's offline prime chains; no new external certificate is needed.

Counts reflect this chosen partial tree, not changes to the frozen parent receipt. Do not take second-cell credit.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H2/Check.py
```
