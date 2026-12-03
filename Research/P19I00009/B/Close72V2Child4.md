# h72 primary 2: secondary height 4 closed

[Close72V2Child4.py](Close72V2Child4.py) regenerates the [exact compulsory split](H72V2Split.md) and selects `v_40043070799=4`. The [carrier verifier](H72V2Child4Carrier.py) reuses the lead's full factored source and [offline primality packet](Packets/H72V2Child4Primes.json), independently checks the sigma product and demand, and keeps this registry active throughout the proof. The binder replays the strict named/nonlinear price, all unnamed interior cases, and the named and genuinely free exterior emitter exclusions.

For the two remaining carriers, the budget pays the other peeled block. The emitter `r^e` has input larger than its whole carrier `Z`, so at least one extra `r` must be paid on top of `Z`; the replay verifies this at the Euler lower endpoint for every matched return pair. Merging each emitter return at its smallest compatible Euler endpoint preserves an upper bound on `r`. Nonramified carrier divisibility forces `r≡1 mod 2d`, with `d=13` or `73`. Before combining different target roots, intersect each target root with this congruence. Its least nonnegative representative cannot exceed the root bound for that target order, or the tighter joint bound from the least common multiple of the orders. CRT composition processes the smallest surviving root list first; each partial least representative is itself a lower bound.

| Block | Matched return pairs | Merged returns | Remaining order tuples checked | CRT attempts | In-range complete residues |
|---|---:|---:|---:|---:|---:|
| `Φ13(T)` | 19,275 | 478 | 405 | 660 | 0 |
| `Φ73(130027)` | 4,921 | 211 | 233 | 390 | 0 |

No division scan was needed. **Secondary height 4 is excluded.** This proof does not exclude primary height 2 or the h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/Close72V2Child4.py
```
