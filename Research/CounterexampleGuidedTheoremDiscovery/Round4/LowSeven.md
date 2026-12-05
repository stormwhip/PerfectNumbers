# Round 4: low `(7,24)` firsts—10 second cells excluded, no whole first

Scope: odd perfect `N ≤ 10^2400`, `7^24 ∥ N`, `19 ∤ N`, and `f = v_Q(N) ∈ {2,4}` for `Q = 31280679788951`. Here `g=v_P(N)` for the pivot named in each row. The [cold verifier](LowSeven.py) reconstructs the original split, verifies the forced pivots using only the two relevant primality certificates from [Forest74](../../Dec04Frontier2400/Root724/Forest74.json), and returns verified `closed` and `open` lists. No Round 3 witness or donor factor label is used as an assumption.

| `f` | Forced pivot `P` | Original exact split size; strict bare tail begins at | Newly excluded by this replay | Still open to this replay |
|---:|---:|---|---|---|
| 2 | `4272842480606632570224757` | 31; `g ≥ 96` | `29,33,37,41,45` | `1,2,4,5,6,9,10,12,13,14,16,18,20,21,22,24,25,28,30,32,34,36,38,40,42,46` |
| 4 | `191484985315002507059575003306297215866032107812407901` | 15; `g ≥ 44` | `1,5,9,13,21` | `2,4,6,8,10,12,14,16,18,20` |

There is **no new whole first, key, or shard**. All exclusions are inside the actually enumerated original split, not just bare tail extensions. Open here means not excluded by these tests, not feasible and not a claim about other proofs of the same cell.

## Abundance and Euler slot

- `σ(Q^4)=5P`; hence `5|N`. If `3|N`, Euler's form gives `3²|N`, since `3≡3 mod 4`. Yet `I(7^24·3²·5)>2`, checked by exact integers. Thus `3∤N` on **all** of `f=4`. As `5,2801,P≡−1 mod 3`, each of their exponents must be even (an odd exponent on any one makes `3` divide its geometric sum). Re-running the exact child enumerator with bans `(19,3)` drops precisely the five formerly compatible odd `g` and leaves the same bare tail. The stronger ban is valid for downstream bounds, not merely this axis.
- On `f=2:g=29`, `P` occupies the Euler slot and `σ(P^29)` is divisible by `3·11·17·31`. Thus each of those four distinct primes has exponent at least two. The cold verifier checks `I(7^24·3²·11²·17²·31²)>2` without factoring the rest of the output.
- On `f=2`, the exact fixed rows force `3` at precisely `g∈{2,5,14,20,29,32,38,41}` among the original 31. The same `I(7^24·3²·5)>2` excludes `5` there, including six of the still-open cells; the return test incorporates this extra absence. We do not assert a global `5` ban on `f=2`.

## Exact return and bounded negative result

For each of the originally compatible `f=2` cells and each surviving `f=4` cell, test both named targets, `Q` and the branch's `P` (82 individual target/cell pairs). `3^5031 > 10^2400` bounds every actual source length by 5031, a conservative bound. A target prime `q` exceeds this bound. Thus every contributing unfixed source `r` has order `d>1` modulo `q` with `d|(q−1)` and `d` dividing its actual length. For the exact contribution `k` the source lies in the lifted exact-order residue set modulo `q^k`, as the remaining length multiplier is not divisible by `q`. The Hensel digit is unique since `q∤d`. An odd `d` is priced at exponent `d−1`, even when the source is actually Euler; an even `d` needs the available Euler slot, `d≡2 mod 4`, and base `r≡1 mod 4`. Candidate filtering uses the mandatory absent primes on the divisor sum of the *short* length `d`; under `2^64` deterministic primality removes composites, above it all integers passing the necessary filters remain candidates. These are lower bounds, not claims of finding actual sources.

The relaxed input partition prices exactly the remaining valuation at the target, allowing repeated bases for a lower bound. The output partition independently multiplies lower bounds on `Φ_d(r)` after removing the target power, the possible factor 2, and all potentially overlapping named debts. The independently run distinct-input refinement retains the first `need` admissible bases per `(d,k)` class and groups them by base in a dynamic program with at most one Euler row. Since any target partition uses at most `need` distinct rows, a hypothetical row outside the retained candidates can always be replaced by an unused cheaper candidate in the same class in this relaxation; this is not a claim that the replacement has the same whole output. Unaffordable candidates are discarded using the exact integer cap. No common-source CRT or joint balancing of `Q` and `P` was tested here.

For `f=2` at `g=33,37,41,45`, the **input-only** filtered return lower decimal floors for target `P` are `2408,2699,2990,3285`; the corresponding unfiltered floors are `2407,2699,2990,3284`. All four are already strict with repeated bases; distinctness proves the same four, no more. Across all 82 target/cell pairs no other return closure occurred. In particular the simple return cuts do not close either hard low even cell `g=2,4` of either first, and no surviving even `f=4` cell is return-closed (the overall single-target floors there range from 294 to 2213). These are tests of the specified relaxations, not a negative statement about actual possible return configurations or stronger bounds.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round4'
python -I -S -B "$d/LowSeven.py" --summary # verified coverage maps, with both axes
python -I -S -B "$d/LowSeven.py" --returns # additionally print all target/cell data
python -I -S -B "$d/LowSeven.py" --summary --distinct # also rerun the slower distinct-base control (~89 s)
```

For composition, import `summary()`; its keys `2,4` are integers and entries include `pivot`, `old`, `bare_tail`, `closed`, and `open`.
