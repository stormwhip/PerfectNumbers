# Additional witness-grown exact-cell closures

The updated [v2 growth packet](GrowthCertsV2.json) adds two more `v_q=6` exclusions: `(4,12)` at floor 2448 and `(12,10)` at floor 2401, leaving 17 of the 41 post-initial cells (and 17 of the original 45). This is a replacement, not additive to the 22 listed below. Run `python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/VerifyGrow.py GrowthCertsV2.json` from the repository root to replay v2.

This supplement is disjoint from the closed set in [Certificates.json](<Certificates.json>) and uses its exact residual sets. New data: [GrowthCerts.json](<GrowthCerts.json>); cold replay: [VerifyGrow.py](<VerifyGrow.py>). Frozen baseline and proof rules are identical to [Proof.md](<Proof.md>).

| Scope | Initial frozen remainder | Initial packet | Growth supplement | Remaining |
|---|---:|---:|---:|---:|
| `(19,30)` exact true cells, `f=1/2/12/18` | 177 | 23 | 12 | 142 (`38/8/46/50`) |
| `(19,46) v_q=6` exact `(v_A6,v_D)` | 45 | 4 | 22 | 19 |

No full key, no whole `(19,46) v_q=6` fibre, no new closed shard. Other `(19,46)` first valuations are distinct strata. The `q^12` level supplement is described separately; counts from distinct strata are not added as one cell count.

## How witnesses were used

Every forest was evaluated against the actual branch. Discovery inspected the minimizing witness produced by `Compose.Forest`; for each active divisor-sum row it enumerated and factored affordable residual outputs. The new/alternate parent assignments only suggest which legitimately prime vertex might supply each output. At replay, an edge cannot add anything unless the exact tested sigma row really is divisible by that child; the exact valuation is recomputed. Forest ownership, reachability, primality, distinct support, and the strict numerical comparison are certified afresh. Of the 22 added `q^6` cells, 17 close under two independent ordinary forest recurrences and 5 use the exact strengthened rules in the first packet; of the 12 added `(19,30)` cells, 3 use ordinary dual replay and 9 use those strengthened rules.

New `(19,30)` cells: `(1,80),(1,96),(2,14),(12,20),(12,92),(18,44),(18,49),(18,62),(18,81),(18,85),(18,86),(18,93)`.

New `q^6` cells: `(2,6),(2,8),(2,16),(2,22),(2,28),(2,30),(4,4),(4,18),(6,4),(6,12),(6,18),(8,2),(8,12),(12,6),(12,8),(12,16),(12,28),(12,30),(16,10),(16,18),(18,18),(22,2)`.

Remaining `q^6`: `(2,2),(2,4),(2,10),(2,12),(2,18),(4,2),(4,12),(6,2),(12,2),(12,4),(12,10),(12,12),(12,18),(16,2),(16,4),(16,12),(18,2),(18,4),(18,12)`.

```text
python -I -S -B -X int_max_str_digits=0 VerifyGrow.py --repo <frozen-baseline-checkout>
```

Co-locate the growth data and verifier with all files in the first packet. The historical module named `Verify` is loaded into its normal distinct import slot; our own sibling verifier is loaded via an explicit path to avoid the name collision.
