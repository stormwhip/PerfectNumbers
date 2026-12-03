# P19_I00009 — `f=12` exact residual

Scope: `N <= 10^2400`, original `(19,30)` key, exact `T^12` with `T=243270318891483838103593381595151809701`; exact second prime `S=130027`. Base: `52f4c867ea2f031a85ccdab2b93a0feec6c8c0b0`. No new original second cell or shard is presently claimed closed. The inherited 39-cell packet loses seven already-credited whole cells `46,80,82,96,100,102,112`; see [Root1930](../../Dec04Frontier2400/Root1930/Proof.md) and the [paired snapshot](../../Dec04Frontier2400/PairedSnapshot.md).

[Domain.py](Domain.py) recomputes the exact raw height list and subtracts the frozen sets with their existing pins. The residual is (all are original whole second cells, not leaves):

- Prime index `h+1` (20): `2,4,6,10,12,16,18,22,28,30,36,40,42,52,58,60,66,70,72,78`.
- Composite index `h+1` (12): `8,14,24,26,32,34,38,44,48,50,54,64`.

All 32 heights have outstanding receiver capacities `(11,h−1)` at `(T,S)`, and certified compulsory owners `17970716453,854308671269`, both contributed by `σ(T^12)`. The initial `X·D` decimal floor is 974–1752. After extracting these and all detected primes ≤3000, the residual cofactor decimal floor is 438–829. This residual includes the shared output cofactor and may be composite; it has not been promoted to a prime or to an exact exponent.

## Exact local bans

[Abundance.py](Abundance.py) proves the following primes cannot divide `N` **within the listed second cells**. It computes actual forced valuations, considers ordinary minima and each possible placement of the unique Euler prime separately, and uses strict rational abundance `>2` in every alternative. No whole cell follows from these bans.

| h | Absent primes |
|---:|---|
| 2 | 5 |
| 8 | 5, 11 |
| 14 | 5 |
| 26 | 5, 11, 13 |
| 32 | 5, 11, 13 |
| 38 | 5, 11, 17, 23, 29 |
| 44 | 5, 11, 13 |
| 50 | 5 |

## Search and checking

[Search.py](Search.py) emits an exact owner-height cover with odd-output completion, multi-receiver price, or explicit `open` leaves. [Check.py](Check.py) reconstructs the original seed; it does not read discovery hints. Every split enumerates all affordable exponents satisfying exact shape, size, and receiving-capacity constraints. The checker also replays native stock V22 trees. Discovery can use `--price-seconds` to give each attempted price a subprocess deadline; an expired attempt is never written as a closed leaf.

The experimental [Linear.py](Linear.py) refines the price for an interior linear Euler prime `q`: strip fixed rows and priced owners from each individual cyclotomic block `Z`. A q in such a block satisfies `q≡1 (mod d)` at index `d` unless `q|d`; these exceptional prime divisors are tested separately. The odd linear Euler shape also fixes `q≡1 (mod 4)`. If the emitted target mass is `M`, combine `q≡−1 (mod M)` with `q≡1 (mod lcm(4,d))`, and put complementary divisor `c=Z/q` in its corresponding two classes. Positive least representatives give a necessary product bound. Exterior Euler is handled separately, reserving even top-up of priced owners and allowing its unique ordinary emitter once. Failure to close in a bounded search is not evidence of existence.

Run from the repository root (Python 3.11+ with assertions):

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Test.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Domain.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Abundance.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Check.py --stock-height 38 --abundance-bans Research/P19I00009/B/Packets/H38Initial.v22.gz Research/P19I00009/B/Packets/H38Resume.v22.gz
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Check.py --stock-height 44 --abundance-bans Research/P19I00009/B/Packets/H44Stock.v22.gz
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Check.py --stock-height 78 Research/P19I00009/B/Packets/H78Stock.v22.gz
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Check.py Research/P19I00009/B/Packets/H78Owners.json Research/P19I00009/B/Packets/H78OwnersHigh.json
```

| Height | Verified packet | Closed terminals | Open terminals | Uncompressed SHA-256 |
|---:|---|---:|---:|---|
| 38 | [Initial V22 with implied bans](Packets/H38Initial.v22.gz) | 23,507 | 88 | `083e08e0d0c306cc4e0f826a856fd507e1d023de0f35923dad6caec84fdbcaf8` |
| 38 | [Resumed V22 with implied bans](Packets/H38Resume.v22.gz) | 26,915 | 590 | `37530fba7c1fc34fa294d5e5f115eb22e7092fe6726792bfe2eff3123a379612` |
| 44 | [Stock V22 with implied bans](Packets/H44Stock.v22.gz) | 29,373 | 279 | `7c7343bbad8a7918f29271eef897efd1c66bdf11f6c12a16c7a6f0cfd2ddc4ab` |
| 78 | [Stock V22](Packets/H78Stock.v22.gz) | 46,403 | 390 | `f3dd4dfaf702ea83b3e8c28efbc6d34957dccbe3777b6baa085e0a8898183a2e` |
| 78 | [Separate owner-height packet](Packets/H78Owners.json) | 16 | 52 | `1fe6af18bb2a0d5095e5fba0f59d88a71835b07de9ecec795eb016c2da0046d5` |
| 78 | [High-owner-first partition](Packets/H78OwnersHigh.json) | 73 | 16 | `ef05d3c5b4deeea973408485b094deb3c7a2b5d45c10190d3a551b60b26cdbf4` |

[Prefix.py](Prefix.py) replays the owner tree before projecting its surviving exact prefixes. The high-owner-first replay excludes every state of h78 with `v_854308671269 ≥ 13`. Its entire open prefix set is `v_854308671269∈{1,2,4,5,6,8,9,10}` without fixing the second owner, or `v_854308671269=12` and `v_17970716453∈{1,2,4,5,6,8,9,10}`. For other exact top-owner heights, the split either verifies individual children or the height is algebraically incompatible from the outset.

The [disjoint h78 descendant graft](H78Graft.md) excludes three additional original owner prefixes and records 35 finer open prefixes. The [analytic graft](H78Price.md) reduces that exact complement to five whole owner heights; the [separate complete height-10 proof](H78V10.md) leaves `{2,4,6,8}`. Do not add leaf counts across alternative packets or interpret counts of open children as counts of candidate integers. The h38 resume updates all 88 initial open states and creates a finer partition, increasing the number of open leaves. [Leaves.py](Leaves.py) independently profiles the first h38 tree: all 88 open states have no assigned Euler owner and remaining size headroom is up to 794 decimal digits (line 35942, explicit `1922507159^8` and `323382274313407144048000796065811867181823^2` beyond the original seed). A concrete unresolved h78 owner state has both shared owners at exponent 2 plus `40043070799²`, with `X·D` floor 1850 and the original target gaps still `(11,77)`. Unbundled stock trials h72, h70, h66 replayed to 815, 864, 1451 open leaves, respectively.

Local worktree: `E:\PerfectNumbers\.agents\worktrees\research-p19-i00009\.agents\worktrees\p19-b-f12`. Diagnostic and raw trial artifacts are in its `.v22-local\b-f12` directory; do not interpret them as repository acceptance packets.
