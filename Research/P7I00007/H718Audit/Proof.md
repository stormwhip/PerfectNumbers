# From a root divisor shard to 44 exact first-axis fibers

[Check.py](Check.py) is a **coverage and provenance check**, not a proof of any of the twelve assigned component scopes. It neither changes a ledger nor treats a path, receipt, or `PASS` for a different component as closure. Read-only command with the registered arithmetic replay of the older 30+2 first-axis proofs:

```text
python -I -S -B -X int_max_str_digits=0 Research/P7I00007/H718Audit/Check.py --history
```

## First level: do not confuse the canonical shard with an exact key

Regenerating the eight ordered root option lists at `B=10^2400` yields the 3,072 ID/root/representative/mode records of the [legacy census](../../FermatRootValuation/Results.csv). Order is `19,7,11,31,13,3,5,17`, hence the 7 branch assumes **19 absent**, not absence of all primes below 7. Index 7 among 412 root-7 options is `P7_I00007`: representative exponent 18, **divisor**, not exact. Thus if `7^a || N` lies in this shard, `19` divides `a+1`; `7≡3 mod 4` forces `a` even. The eligible sequence is `18,56,94,...` (stride 38). The exact product `7^a σ(7^a)` divides N, since the sigma is odd and coprime to 7. It fits up to `a=1386`; the first subsequent candidate `1424` and all larger violate the bound. This gives **37** actual candidates, not one.

Reapplying the archived ordinary-root filter to those 37 leaves 20; direct replay of the older Gemini certificate for `a=1120` leaves 19. The hash-pinned accepted [Evening](../../EveningMerge/Audit.json), [Night](../../NightMerge/Audit.json) and [Midday](../../Midday/Delta.json) ledgers record these disjoint subsequent removals for this shard:

| Accepted scope | Removed root exponents `a` | Remaining |
|---|---|---:|
| Evening | 930, 1044 | 17 |
| Night | 208, 436, 474, 550, 588, 664, 702, 778, 816, 892, 1006 | 6 |
| Midday | 94, 132, 246, 322, 360 | 1 |

At every step the checker **subtracts exact accepted pairs** and compares the resulting set with that stage's stored row. It does not rerun all historical packets for all eight roots; these three accepted ledger families are inherited. The surviving pair is `(7,18)`. The [FinalSprint ledger](../../FinalSprint/Delta.json), two subsequent paired key/shard maps, and the [December legacy snapshot](../../../StudyDec02/Key11x6/OpenFrontier.json) agree. On the last snapshot the checker reconstructs the full inverse from shard rows, checks 32 open shards / 39 distinct keys / 42 edges / 26 singletons, and tests deletion of `(7,18)` **as a what-if**: exactly this one shard becomes empty. This is not a global OPN bound or a claim about the other 31 shards in that snapshot.

## Second level: the first-pivot exponent partition

Now fix `7^18 || N`. Exact arithmetic gives `σ(7^18)=419P`, where `P=4534166740403`; both factors are proved prime by integer trial division. Thus `h=v_P(N)≥1` and `7^18·419·P^h | N`. This product has 2,398 digits at `h=188` and 2,410 digits at `h=189`; exact comparisons prove the strict raw tail `h≥189`. `P≡3 mod 4` excludes **all 94 odd h** below the tail. For every remaining even h form `X=7^18P^h`, `S=σ(X)`, `D=S/gcd(X,S)`. Then `lcm(X,S)=XD | N`. Reject a 19 divisor of S, exact oversupply, `S>2X`, or `XD>B`. In that order precisely 5 are forbidden by 19 (`18,56,94,132,170`), 45 more by size, and none by oversupply or abundance. **44 exact h remain.**

The [30-fiber packet](../../FinalNight2400/LowSeven/Low18.json.gz) covers `10,14,16,20,24,26,32,34,38,44,48,50,52,54,60,62,64,68,70,72,74,76,78,80,82,84,86,88,90,92`. Separate prior witnesses cover [h=8](../../FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json) and [h=66](../../GeminiFrontier/November28/Certificates.json). `--history` actually reruns their registered arithmetic, then compares its complete domain and complement with the independent calculation. The remaining exact component scopes are

`2,4,6,12,22,28,30,36,40,42,46,58`.

The checker requires disjointness and exact set equality, not a sum of cardinalities: **30 + 1 + 1 + 12 = 44**. A separate acceptance driver must pass the full proof for **every one** of those twelve components before concluding that `(7,18)`—and hence its unique remaining divisor shard—is closed. This audit deliberately makes no independent component-status assertion for h=30 or any other member of the twelve.
