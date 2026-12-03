# P19_I00009 independent audit (G)

Frozen base: `52f4c867ea2f031a85ccdab2b93a0feec6c8c0b0` (`origin/main` at worktree creation). Hypotheses: odd perfect `N≤10^2400`, exact `19^30∥N`; no canonical predecessors for root 19. **Neither the key nor singleton is closed.**

## Baseline reconstruction

[Rebuild.py](Rebuild.py) uses `X=∏p^e`, `S=∏σ(p^e)`, and `D=odd(S)` with *all* exact bases stripped. It checks exact oversupply independently and rejects Euler incompatibility, `S>2X`, or `XD>B`, retaining equality. For a new forced prime `r` with incoming `c=v_r(D)` it increments from `c` while `XD r^(e−c)≤B`. The first violating bare exponent is a strict monotone tail; an already-paid power is not charged twice. Prime subjects are authenticated by deterministic 64-bit tests or offline ECPP.

The [exact manifest](SecondBaseline.json) gives 23 initial first exponents, tail 62; the historical complete firsts remove 19. The four raw second sizes are `53/11/70/80` with tails `215/31/283/213` under firsts `1/2/12/18`. Positive certificate-coordinate differences give `214→177→154→142→120→118→90→78→53`. Three price-vs-tree duplicates are counted once. The final original forced split `(12,82)` is required; the historical [older aggregator](../../Dec04Frontier2400/PairedAudit/Frontier.py) alone returns 54. The whole first 1 proof instead uses `v_327689(S)=1`, its only potential Euler already fixed at `T`; even ordinary heights have length ≤4870 by a power-of-3 capacity guard and `327689−1=8·40961` has no eligible odd order. This removes exactly the remaining 25 second cells on first 1, without strengthening assumptions on other fibers.

The h6 original-open reconstruction uses the authenticated stock [grid](../../Dec04Frontier2400/Root1930/Paired/H6Grid.json.gz) and extracts actual five-row open states, checking each auxiliary pivot is forced and independently admissible. The 90 stock grafts and 44 initial prices have intersection 26. The additional certified positive coordinates from `UnionH6.py 2` must be joined, then `(16,187304926621,2)` must be separately replayed and excluded with `RecursiveBans.py KGe16x2`; at this base the historical aggregator does not include that last certificate. A published residual is used only for comparison after taking set differences.

## Anchor 16 and new graft

[Anchor137.py](Anchor137.py) independently enumerated and authenticated both parent splits and every descendant split in the two partial certificates plus all six actual open-child replacements in `End16`. Stock V22 verified 38,599 native closed leaves; 34 price leaves independently checked strict with minimum integer floor 2415. All chosen targets had positive deficits and proved prime, with minimum margin over the affordable-length guard 187,304,922,093. Across the calls, 539 distinct `(p,d,j)` lift sets were verified for unramified exact order, cardinality `φ(d)`, and distinct reductions; no probable-prime argument was used. Before the six replacements the open lists were `4,6,10,12,16,18,36,40,42,46,48` and `4,6,10,12,18`. Afterward:

| Exact `v_187304926621` (anchor at 16) | `v137` prepaid | Strict bare tail | Baseline remaining `v137` |
|---:|---:|---:|---|
|16|2|244|6,10,36,40,42,46,48|
|18|1|222|4,6,10|

[Check46.py](Check46.py) cold-replayed A's new `(f,h,a,s,i)=(2,6,16,16,46)` tree from six exact rows, with **no seed bans, present flags, or prescribed Euler**. Its two new factors divide `σ(137^46)` and were authenticated; the stock tree accepts its own `ban-abund 7` deduction. Result **1 closed / 0 open**, stock depth limit 253, LF SHA-256 `132e2c253977a011dcf5d65cdcf7961c476eb3aa3badbe23e162e635afcbd82e`. [Check48.py](Check48.py) separately authenticated `(2,6,16,16,48)`, with a fresh rational partial-abundance proof that `5∤N` in h6. It does **not** assume `7∤N`. Without the proven 5 ban the stock tree rejects line 89; with that ban, it gives **56 closed / 0 open**, depth 253, LF SHA-256 `598d0975d7aa69c585800169bbaeb20b7a784681af2cb091ce23f8c6c63da419`. These two trees remove 46 and 48 from the first row only; neither original tuple nor the whole second cell closes.

## Euler pricing qualification

The internal `linear` return-price component of stock `ManyTargets`/`OwnerReserve` may only be used on Euler bases not already charged as named ordinary owners. The **final minimum** of the two stock bounds nevertheless covers named linear Euler: the named special-price iteration starts at exact incoming `c`, accepts `e=1` when eligible, and replaces exactly that owner's ordinary price with the attained `q/M(q)^2` before taking the worst one-owner discount. The name `high` is misleading for the component covering that branch. [NamedEuler.py](NamedEuler.py) replayed the actual `12/80` and `12/82` leaves: 123/159 strict price leaves, 453/466 matched named exponent-one eligibility instances; all 919 satisfied `worst ≥ ordinary[q]/ratio(q,1)`. The minimum price floors were 2400 and 2404, with strict integer comparisons against `10^2400` in both cases. No new inert-lock positive certificate was reported; [InertAudit.py](InertAudit.py) is an independent acceptance checker for candidates, not an exclusion claim.

All entry points use `python -I -S -B -X int_max_str_digits=0` with assertions enabled. `Rebuild.py --h6 <cold-stdout>` requires the last line printed by `Research/Dec04Frontier2400/PairedAudit/UnionH6.py 2`. Check `RecursiveBans.py KGe16x2` separately. `Check46.py` takes the original candidate V22 text and its registry JSON. The audit does not modify any shared ledger.
