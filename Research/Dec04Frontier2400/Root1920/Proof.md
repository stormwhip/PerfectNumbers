# Canonical (19,20) — whole first fibers at 68443621

**The key remains OPEN.** This scope uses no extra bans or support assumptions. It does not treat a support-mask exclusion or a lower bound as a whole first-fiber proof.

## Exact factorization and domain

`σ(19^20)=39678305316298511426319801=3·127·701·70841·30640261·68443621`.

All six factors are distinct certified 64-bit primes. Let `q=68443621`, the largest forced prime, and `f=v_q(N)`. For a hypothetical odd perfect `N≤B=10^2400`, the integer `19^20·(σ(19^20)/q)·q^f` divides `N`. The strict monotone tail starts at `f=301` (even though parity and stronger tests discard some much earlier values). For the finite portion the replay applies Euler parity, exact prefix oversupply, partial abundancy, and forced-divisor size, retaining equality. If `X=19^20q^f` and `S=σ(19^20)σ(q^f)`, these last tests use `S≤2X` and `X·S_odd/gcd(S_odd,X)≤B`, after ruling out oversupply into the fixed valuations. Stock Compose arithmetic and a separate integer implementation agree: the live domain is all `1≤f≤150` except `f≡3 (mod 4)`, exactly 113 heights. These are necessary tests only.

## Prior coverage and independent check

Historical [SupportSplit](../../SupportSplit/Readme.md#L19-L24) excludes the single complete eight-root support `{3,5,13,19}` at this key; [Flash Theory](../../FlashOvernight2400/Theory/Theory.md#L39-L52) and the [Dec01 forest analysis](../../GeminiApp20261201/OriginalProof.md#L242-L249) report strengthened lower bounds, not complete first fibers. The bounded repository search found no prior whole-fiber certificate on this axis. This statement is not a full historical replay.

The 23 heights `f≡4 (mod 5)` in the live domain have a common independent abundance proof. Since `q≡1 (mod 5)` and `ord_11(q)=5`, every such row forces both 5 and 11. Prime 3 is already forced. Both 3 and 11 are `3 mod 4` so occur to exponent at least two, and 5 occurs to exponent at least one, even if it is Euler. Multiplying the abundance of `19^20·3^2·5·11^2` gives exactly `2407150522522109693196734594/1196943891674489721420007295 > 2`. The replay checks this independently, but the 23 fibers are only counted once, through their V22 proofs.

## Replay and limits

```text
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1920/Replay.py
```

The cold replay exited 0 in 6.011 seconds: 39 complete first fibers proved, 74 left open. The [replay](Replay.py) reconstructs every seed solely from the certified pivot and exact height, rejects unfinished candidate trees, and invokes the frozen V22 checker. Donor hints and search data are not inputs to acceptance. [Receipt.jsonl](Receipt.jsonl) records the exact certified and open heights, forest counts, and the independent mod-5 overlap. The [focused failure log](FocusedTrials.json) separately records the unresolved descendants in seven deeper donor runs and one further `f=126` attempt; none yields an exclusion. Neither an incomplete tree nor a search time limit is an exclusion. There is no claim for a complete key, a shard, or a divisibility-lifted result.
