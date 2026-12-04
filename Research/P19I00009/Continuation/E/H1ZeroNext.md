# T/19 follow-up on the exact no-three v5 mask

The [checker](H1ZeroNext.py) starts from the 272 labels in the [previous exact v5 complement](H1ZeroBudgetManifest.py), for `(f,h,v3)=(18,1,0)` only. It strengthens the [T/19 market](H1ZeroMarket.md) by also enforcing the other fixed receivers' cumulative capacities in the DP. The affordability, input-product, named support, and strict final rational comparison are unchanged. In both the named and optional columns, all fixed receiver valuations are now exact coordinates. A discounted source at a base may be chosen once, never twice.

The first follow-up closes all 20 tested labels: the earlier bound was insufficient at `476,480,488`, and the 17 other labels are the highest-ranked previously untested ones by the old exact five-height size floor. The bounds have respective minimum floors 2456 and 2504 for these groups. This takes **272→252**. All cuts are on the exact `v5` axis and are not intersections with or subtractions from the older 2,413 least-extra-prime pairs.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1ZeroNext.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/E/H1ZeroNext.py --manifest
```

The checker recomputes each exact strict cut with a single shared lift census; the manifest provides the exact inherited input set, exclusion set, and complement, without rerunning the already proved 57 input exclusions. The [additive checker](H1ZeroExtend.py) starts from the resulting 252 coordinates and replays only its additional batches. The parent binder must authenticate the predecessor before attributing the combined coverage. No whole cell or whole `v3=0` layer is closed.
