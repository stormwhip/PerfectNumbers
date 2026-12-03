# h72 height 4: highest exact secondary-owner branch excluded

Within the original h72 cell fix `v_854308671269=4`. [H72V4Child.py](H72V4Child.py) checks the complete six-prime factorization of `σ(854308671269^4)` using deterministic 64-bit checks and the reused [offline ECPP chain](Packets/H72V4Primes.json). It certifies `Q=2381199103376877204150795161` at valuation at least one, then regenerates all eight immediately compatible exact heights at `Q`: `1,2,4,5,6,8,9,10`.

The separately tested exact height `v_Q=10` has a strictly over-budget three-target price. The target gaps are `(11,71,3)` at `(T,130027,854308671269)` and there are nine authenticated named owners. Named/nonlinear and remaining linear lower price floors are **2905** and **2701**, both strictly above the proof threshold. No additional factorization, native tree search or emitter CRT enumeration was used on the new row.

The follow-up acts only on `v_Q=9`. In this case `Q≡9≡1 (mod 4)`, so the sole Euler row is already fixed; the new fixed-output capacities and all twelve named primes are determined independently on that exact child. The strict ordinary price has floor **2891**; no other Euler placement or search is needed. The two replays exclude distinct exact children, not a joint premise.

An independent bounded follow-up acts only on `v_Q=8`. Ten named owners are authenticated from the new exact state. The named/nonlinear and remaining linear price floors are **2855** and **2652**; both strict exact prices exceed the cutoff.

At `v_Q=6`, a [cache lookup](https://factordb.com/index.php?id=1100000004634713846) found candidate factors of the new sigma, but the proof does not use or need those factors. It recomputes the exact output and uses seven authenticated named owners. The exact named/nonlinear and remaining linear lower price floors are **2783** and **2508**, respectively, both strictly over the cutoff.

At `v_Q=5`, `Q` is the fixed Euler prime. The [source cache](https://factordb.com/index.php?id=1100000015411836959) supplied three useful small primes `34499,63455983,1639195603`; the proof authenticates them and checks exact unmet-output divisibility. It makes no assumption about the composite residual of the new sigma. Fourteen named owners give a strict ordinary price with floor **2827**.

At `v_Q=4`, the initial ordinary hint set was insufficient (linear floor 2346). The [exact source cache](https://factordb.com/index.php?id=1100000000468794492) supplied the factorization `σ(Q^4)=5·R`; the replay verifies its product and authenticates `R` using a [new offline ECPP chain](Packets/H72V4Child4Primes.json). With this new mandatory owner, the two strict price floors are **2850** and **2673**.

At `v_Q=1`, `Q≡1 (mod 4)` is the fixed Euler prime. The [source cache](https://factordb.com/index.php?id=1100000000492727952) supplied four factors of `Q+1`, including the square of 3. The replay checks `Q+1=2·3²·34499·3834570250630255311991`, authenticates the large prime with an [offline ECPP chain](Packets/H72V4Child1Primes.json), and recomputes the ten named owners. The strict ordinary price has floor **2711**.

At the remaining `v_Q=2`, the [source cache](https://factordb.com/index.php?id=1100000000464160637) yielded six distinct factors of `σ(Q²)`. All fit in 64 bits; the replay verifies their deterministic primality and exact product. With 13 authenticated owners the named/nonlinear price floor is **2777**, excluding those Euler roles, but the remaining linear price floor is only **2367**. This is a partial Euler-role restriction, not a child exclusion. Run this diagnostic without `--check` so it does not assert a false closure.

**Exact secondary complement:** `v_Q=2` under `v_854308671269=4`. The primary height 4 and h72 remain OPEN; the [primary-height complement](H72V12.md) remains `{2,4,6}`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 10
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 9
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 8
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 6
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 5
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 4
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py --check 1
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Child.py 2
```
