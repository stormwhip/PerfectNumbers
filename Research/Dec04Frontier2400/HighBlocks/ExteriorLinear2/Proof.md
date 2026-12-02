# Leave-one-emitter-out ordinary net premium at `(31,268):f102`

Scope: `N≤10^2400` in the canonical last first fiber with bans `7,11,19`, Euler base `q>10^8`. Fix any one actual ordinary owner `r≤10^8`. Define `g_x=31^{v₃₁(σ(x^h))}3229^{v₃₂₂₉(σ(x^h))}` at each exact ordinary row `x^h`, and `C_x=max(1,x^h/g_x²)`. The paid small rows are all nonfixed ordinary bases other than `r`. The [old premium](../../../Conserved2400/D/Proof.md#L13-L23) is `∏C_x>10^42` **without** any omitted owner. It cannot be charged unchanged after pricing a particular small Euler emitter separately.

**Claim.** After removing `r` the product is still `>10^12`. If the removed owner emits `q`, the product is `>10^30`. The respective validated recursions visit 509 and 41,507 nodes. These are disjoint premiums over exactly the other small ordinary owners, not second charges on already priced rows.

## Finite replay

The [checker](Verify.py) imports the historical `Premium.bank`, `Premium.cost`, and `Abundance.children` to regenerate the original small-owner exceptions, exact net row costs, and named obligations. The exceptional bank has 1,203 bases and 1,204 base/exponent pairs. Outside the exceptional entries, `C_x≥x^{h/2}`: for `h≤248` the bank enumerates all strict exceptions from LTE and complete lifts, while `h≥250` has the historical finite-lift cap. The fixed exact rows and the certified bound for all bases `>10^8` are unchanged. Neither compulsory anonymous block contributes a fixed small prime.

State records decided actual exponents, accumulated named outstanding lower exponents, paid product, partial abundancy, lower bound on unused freely chosen primes, and whether the unique uncharged owner has been selected. At an outstanding named owner, try it first; otherwise branch over the smallest unchosen small owner. Either the chosen row is the free one (if unspent) or its exact even exponent is charged. Exponent enumeration stops only past the last exception and when the lower bound `x^{h/2}` already exceeds the remaining budget. Every charged child obligation still applies if its receiving owner will later be the free row. For that free row omit all outgoing obligations and relax its exponent without imposing an upper bound from its cost; this enlarges the search. Dropping its named exponent demands also only enlarges the search. The emitter constraint is used solely as `σ(r^h)≥q`, not a presumption about which precise Euler prime it emits.

For upper-abundancy estimates, a free row contributes at most `r/(r−1)` and all still-unknown exceptions are allowed for free at their own upper abundancy. Each positive nonexceptional paid row costs at least `x`; given the current product, this bounds their count. If the next unknown prime is at least `s`, every nonexceptional slot (plus one potential future free row) contributes at most `s/(s−1)`. The resulting upper envelope is nonincreasing in `s`, so an exact binary search finds the final candidate bound. The sentinel requires a disproof of attainability instead of silently dropping large possible small rows. The large-base tail `10^8/(10^8−300)` is inherited; at most 300 such bases are allowed by the horizon.

**Overabundance uses the lower, not upper, value of the free row.** With no minimum emitter size use `h≥2`; when it emits `q>10^8`, choose the first even `h` whose full output is at least `10^8+1`. Temporarily replace the free row's upper factor by its abundancy at that minimum before comparing with 2. At least one actual large base is omitted from this partial product, so equality also contradicts perfection. In contrast, upper-bound tests retain the free upper factor. This distinction is necessary; using the upper value for both would falsely prune.

## Consequence for the small exterior emitter

Now take a **linear exterior Euler base**, and let its unique nonfixed emitter be the small removed owner `r`. Write `M=31^i3229^j` for the true Euler return and `K=g_r` for the true emitter return. Reuse the [previous unique-emitter inequality](../ExteriorLinear/Proof.md#a-charge-for-the-unique-emitter-without-purchasing-the-same-row-twice) with raw loss `2^297` at scale 20, ordinary reserve `D^(1/8)`, and emitter output `r^h>2qK/3`. The new leave-one-out premium can be charged on **other** small owners only and is disjoint from both the separately paid emitter row and the internal reserve. With `Y=31^268·3229^101`:

```
X^40 D^5 Y^78 10^1200 · 2^40 · q^80
    < B^40 · 2^594 · 3^40 · M^78 K^38.
```

Thus at the origin `M=1`, zero-return `K=1` now gives `q≤137331734404428570042027078`, compared with the old all-emitter scalar `1571667106210709147465544288920934815352`. The checker prints exact origin and low-axis caps for `K=1` and `K≤10^10`. This improves the small-emitter position of the structural comparison; it does not prove that all emitters have low return, or close an Euler coordinate or key.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear2/Verify.py
```
