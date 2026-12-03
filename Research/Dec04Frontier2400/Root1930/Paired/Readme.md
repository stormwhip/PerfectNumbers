# (19,30) paired exact frontier — f=2

Bound throughout: `N ≤ 10^2400`. The first forced prime is `T=σ(19^30)`, and `Q` is the historical second pivot under exact `v_T(N)=2`. The input set is the frozen 118-cell complement, not 118 newly excluded cases. Four **disjoint complete second cells**, formerly open, now close:

| h = v_Q(N) | Checking entry | Receipt |
|---|---|---|
| 1 | [H1Check.py](H1Check.py) / [complete tree](H1Full.tree.gz) | stock from `seed(2,1)`, 1,093 closed / 0 open; SHA-256 `645040cb4cd2a525d708dbc13b8b35e2b40a8f9b94509b7edc1a87610be93f58` |
| 2 | [GridCheck.py](GridCheck.py) / [combined tree and local chains](H2Grid.json.gz) | stock from `seed(2,2)`, 7,111 / 0; `4a7206f359214e26e7296f2d4295003aa5f799b18044f314bd1e3d3a76ce5038` |
| 4 | [Complete4.py](Complete4.py) / [last three subtrees](H4Complete.json.gz) / [receipt](H4CompleteReceipt.json) | stock from `seed(2,4)` plus all 21 exact open-state replacements, depth budget unchanged, **325,451 / 0**; last-three packet hash `e7383c13b50a028d495d779f3d892d5330281dbf0319232eb1b65a394afe67b3` |
| 10 | [Check.py](Check.py) / [last child](H2.tree.gz) | exact `v_467187333647=2`: 37,744 / 0, `9e87426c76a059e790dfcbaa12f88ea3aeffa54291c26b629739d36b444d1caa`; other 15 siblings and tail are rechecked by the original h10 verifier |

The four additions alone change `33/5/39/41 → 33/1/39/41`, or **118 → 114**. Other agents' complete exclusions must be counted separately. **Whole first fiber f=2 remains open**: only second height `6`. No key, shard or other first fiber is closed by this packet. Earlier C², C6/A4 and h1 subtrees are subsumed; their leaf counts must not be added to the complete second-cell count.

## Replay

From this directory (or use the full relative paths), with ordinary Python:

```text
python -I -S -B -X int_max_str_digits=0 H1Check.py
python -I -S -B -X int_max_str_digits=0 GridCheck.py
python -I -S -B -X int_max_str_digits=0 Check.py
python -I -S -B -X int_max_str_digits=0 Complete4.py
python -I -S -B -X int_max_str_digits=0 Frontier.py
```

No producer, network or database is used by acceptance. Source rows, Euler parity, prime-power exactness, exclusions, valuations, independent primality witnesses and native operator premises are all reconstructed. ECPP covers all used primes exceeding the deterministic 64-bit range. The hash in the table is for the **uncompressed normalized V22 tree**, not for its registry or gzip wrapper. `--build`, `--pack`, `--promote` are discovery/assembly flags and not needed to verify (do not use during cold acceptance).

The [cold allowlist](ColdIndex.json) distinguishes acceptance inputs from discovery. `h=4` is a multipart proof because the fully flattened tree exceeds the unchanged stock verifier's 32,000,000-byte per-input cap: the 124,775/21 base is replayed, with 18 closed replacements in the first overlay and 3 in the last packet. Each replacement consumes the root-relative residual depth. No operator, depth or size policy is relaxed.

### Historical intermediate grids and remaining h6 cell

For `h=4`, [H4Check.py](H4Check.py) and the immutable [root packet](H4Grid.json.gz) replay 124,775 closed / 21 open, with the complete coordinate list in [H4Receipt.json](H4Receipt.json). For `h=6`, [KCheck.py](KCheck.py) and the immutable [root packet](H6Grid.json.gz) replay 74,820 / 176. The [h6 overlay](H6Overlay.json.gz) deletes exactly 85 of these open pairs by checked subtrees, giving **104,351 / 91**. [H6OverlayReceipt.json](H6OverlayReceipt.json) lists deleted coordinate IDs with their tree hashes, and all residual `(anchor exponent, forced second prime, second exponent)` coordinates. The [v2 overlay](H6Overlay2.json.gz) deletes a further five original pairs: `(2,14),(22,20),(22,22),(22,26),(22,30)`. Its [v2 receipt](H6Overlay2Receipt.json) gives **118,744 / 86**. Use `Overlay.py 6 --v2`. No root from another agent's target-pricing proof is counted here.

```text
python -I -S -B -X int_max_str_digits=0 H4Check.py
python -I -S -B -X int_max_str_digits=0 KCheck.py
python -I -S -B -X int_max_str_digits=0 Overlay.py 6
```

[Overlay.py](Overlay.py) first replays the original unrestricted root and collects its actual open states, checks equality of the complete exact/ban/present state and remaining depth budget at each graft, and requires a proof with zero open leaves there. All input trees and ECPP chains used by cold verification are immutable packet data; `Work/` is discovery scratch and **is not required** for these replay commands.

## Reusable strategy

* h10: `σ(218264004720660485654257²)=3·25770158115487210153·616205968976581078213579273`. Certifying both primes makes the last conditional price search small. The whole P² tree no longer needs either a conditional seed or trust in a graft line.
* h1: `Q+1` forces **both** a 61-digit prime and `79231663810543`. Splitting the latter at large exponents of the former is cheaper than blindly increasing node count. At height 2, there was one propagation-depth residual. Three checked donors from its exact sigma rows close it with a terminal `price`, without increasing depth.
* h2: `σ(Q²)=3·61·U·A·C` exactly as in the [baseline](../F2H2/Readme.md). Split `C`, then `A`, then `U` on the hard `C=4` row. At `(C,A,U)=(4,6,10),(4,6,12)` the fixed output primes' own sigma rows make a priced continuation possible. The accepted tree is from `seed(2,2)` and needs no external induction or assumptions about unsplit cofactors.
* h4: the same one-line `minover 3 5 11` excludes all live `v_147136328051 ≡ 4 (mod 10)` (4 to 64, and already-excluded 74); this is a finite disjoint valuation family, not whole-cell credit.

Discovery used [FactorDB](https://factordb.com/) as hints (for example [σ(C²)](https://factordb.com/index.php?id=1100000000438468746)), local exact division/factorization and PARI `primecert`. Neither probable primality nor the status of an unknown cofactor is an acceptance argument.
