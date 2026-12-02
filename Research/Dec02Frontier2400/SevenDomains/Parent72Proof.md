# Full closure of the frozen `42,2,72` parent of canonical `(7,12)`

Assume an odd perfect `N ≤ 10^2400` with exact rows `(7,12)`, `(16148168401,42)`, `(173,2)`, `(3,72)` under the canonical ban `19∤N`. This is a separate [frozen null parent](../../GeminiMorning2400/Key7x12/Residual4.json) from the already closed [`42,2,66`](Parent66Proof.md). The [exact input domain](Domains.json) proves primality and compulsion of `9460375336977361`, rules out all `h ≥ 93` by a strict lower bound on `N`, and rejects 67 of the 92 pre-tail exponents. Every one of the other **25** exact exponents is covered, exactly once, by the proof table below.

| Exact first exponent(s) | Independent proof packet |
|---|---|
| 1 | [Euler72](Euler72.json.gz) |
| 2 | [Nested72H2Exact](Nested72H2Exact.json.gz) |
| 5, 21, 25, 30, 32, 33, 36, 38 | [ShortParents](ShortParents.json.gz) |
| 6 | [Nested72Complete](Nested72Complete.json.gz) |
| 8, 16 | [OrdinaryShort](OrdinaryShort.json.gz) |
| 10 | [Public72H10](Public72H10.json.gz) |
| 12 | [AdaptiveShort3a](AdaptiveShort3a.json.gz) |
| 13, 20, 22, 26 | [ShortDeep](ShortDeep.json.gz) |
| 18 | [Support72H18](Support72H18.json.gz) |
| 28 | [AdaptiveShort2](AdaptiveShort2.json.gz) |
| 37, 40 | [ForestWave4](ForestWave4.json.gz) |
| 41 | [Compact45](Compact45.json.gz) |
| 42 | [ForestWave3a](ForestWave3a.json.gz) |

## Four new first-exponent exclusions relative to the 262-cell ledger

* `h=10`: direct strict forest, decimal floor **2505**.
* `h=6`: split on compulsory prime `65415293913810879186763765258759024743242170438623241990848261877725852093371788013473`. The checker certifies the entire tail `k ≥ 16`, rejects 10 pre-tail values directly, and checks forests at `k=2,4,6` and exact abundancy contradictions at the two eligible Euler cases `k=1,5`. No `k` remains.
* `h=18`: split on the eight support masks for primes `(11,13,17)`. Four masks with two or more present are excluded by exact integer abundancy. For none or exactly one present, each verified forest starts with the genuine compulsory primes of that mask and only bans another prime if an exact mode-aware abundancy inequality proves absence. All four forests are strict. No factorization or squarefreeness assumption is made about the anonymous 288-digit block.
* `h=2`: split on `29832900505496508718289054500561`, a named certified factor of the first pivot's exact emission. The checker certifies tail `k ≥ 46` and rejects 34 finite values by arithmetic. It checks ten strict forests for ten of the other values, including strict decimal floors **2477** and **2840** for former blockers `k=2,6`. At the remaining `k=10`, use the embedded exhaustive eight-mask support proof: four exact abundancy contradictions and four strict forests. This delegation is bound to the exact rows, including `h=2,k=10`, and no factorization of its anonymous 315-digit block is used.

[VerifyParent72.py](VerifyParent72.py) checks the frozen domain and every reported exponent, with no duplicate or uncovered case. New [nested h=2 packet](Nested72H2Exact.json.gz) SHA-256 is `da37413e8b86b52e50831473931bcc308d94cf868fff235507eb1d3c1273f593`; the [h=18 support packet](Support72H18.json.gz) SHA-256 is `c711930b53bf3fac2bcd887ccc3cf81a25af8565a0dfb2287c9b6af729c74c64`. The [nested checker](ShortSplit.py) accepts an embedded support proof only when all of its support masks are closed. The cold proof uses only the supplied integer kernels, immutable certificates and the SHA-pinned input.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/VerifyParent72.py
```

Together with [the prior receipts](LedgerAfter66.md), this reaches **266** distinct top-level exclusions from the **1,069** expanded obligations and **803** remaining (734 ordinary, 69 Euler), with **two** entire parents now closed and **20** of the former 22 still open. This does not close a key or a shard; the 154 already-expanded baseline cells remain outside this packet.
