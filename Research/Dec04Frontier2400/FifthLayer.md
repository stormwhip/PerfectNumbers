# Euler exponent five in the canonical (31,268) key

## Exact statement and scope

Assume `N≤10^2400` is odd perfect and is in canonical `(31,268)`, so that `31^268∥N` and `7,11,19∤N`. The [historical first-fiber result](../AstraFinalAfternoon2400/Checkpoint.md#L14-L16) reduces this key to `3229^102∥N` (see also [fixed-fiber assumptions](HighBlocks/BaselineAndLTE.md)). The following cover is written at that exact first fiber. **Conclusion: `α=5` is impossible throughout this key.** The already published exclusions of `α≥9`, with Euler's `α≡1 mod4`, leave only `α=1`. That **linear Euler** case is not part of this cover, so the key and its shard stay open.

## Disjoint cover of α=5

First partition by the two valuations of **`q+1`**, not of the full `σ(q^5)`. The [published exact non-origin exclusions](../Dec02Frontier2400/AxisNineProof.md#L11-L13) deal with both axes and all doubly positive coordinates; see the [joint proof](../Dec02Frontier2400/Reserve8FiveProof.md). At the origin, take the actual returns `(i,j)=(v₃₁(σ(q^5)),v₃₂₂₉(σ(q^5)))`. There may be true nonlinear return even in that origin.

| Regime | Treatment |
| --- | --- |
| Origin, `q` divides `D` (either rough block) | [Exact internal CRT and reciprocal scan](HighBlocks/InternalFifth/Proof.md) for all multiplicities and returns |
| Origin, exterior `q≤1000` | Eight bases, all excluded by [the published small packet](../Dec02Frontier2400/VerifyOrigin05Small.py); [independent census](FifthCensus.py) regenerates the complete small domain |
| Origin, `1000<q≤10^7`, `q≡1 (mod 3)` | [Published near packet](../Dec02Frontier2400/VerifyOrigin05Small.py) closes 17,301 |
| Origin, `1000<q≤10^7`, `q≡2 (mod 3)` | [Complete omission packet](../ExactPricing2400/NearPilot/Proof.md): 17,372 incl. four historical |
| Origin, exterior `10^7<q≤10^8` | [Complete band with both mod-3 classes](../ExactPricing2400/OuterBand/Readme.md): 266,634 incl. 4,677 historical |
| Origin, exterior `q>10^8`, true `(i,j)=(0,0)` | [Published zero-return strict tail](../Dec02Frontier2400/Origin09Proof.md#L9-L9), repeated in the [integer census](FifthCensus.py) |
| Origin, exterior `q>10^8`, true `(i,j)≠(0,0)` | [Independent Nielsen/Hensel/CRT cap and exact exterior-positive certificate](../ExactPricing2400/OuterPositive/Proof.md): 78,809 qualified primes, all excluded |

Every numerical count is for entire pairs in its finite residue regime, not for linear coordinates or providers. Use these packet theorems disjunctively; their reserve or small-row premiums are never multiplied across cases. The cap and price proofs in this ledger inherit the published `1/8` reserve, ordinary bank, and (where stated) `10^42` small-base net premium. The individual backends do not reproduce all those historical theorem proofs. No result here bears on the rest of the global `10^2400` frontier.

The [layer-specific cold entry](ReplayFifthLayer.py) runs the finite checks on both historical and new disjuncts. It uses standard-library Python with assertions enabled; the isolated end-to-end run passed all 16 invocations in 2,513.625 seconds on the research host. `--components` lists exactly what it runs.

```sh
python -I -S -B Research/Dec04Frontier2400/ReplayFifthLayer.py
```
