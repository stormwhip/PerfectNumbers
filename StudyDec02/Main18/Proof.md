# $(11,18)$: exact increments and the two outstanding cells for integration

Let $t=6115909044841454629=\sigma(11^{18})$ and $z=3349427$. We work only under the canonical prefix, $N\le 10^{2400}$, odd perfectness, and the corresponding forbidden primes 19 and 7. A closed row is conditional on **all** exponents in its prefix. The [packet](Packet.json.gz) is a supplement, not a whole-key certificate. Its SHA-256 is `af082d1075de14df2f9965e788250113990d988c1323be170f34df17dd16c243`.

| First exponent | Second exponent | Scope added here |
|---|---|---|
| 8 | 4 at the 23-digit original pivot | Complete; the 73-digit child has domain `{4,10,12}`. At 4, forced 3,5,79,109 contradict abundance whether $v_3=2$ (forcing 13) or $v_3\ge4$. |
| 30 | 6 at $z$ | All 10 valuations of the 34-digit child. Its Euler-at-one child forces ordinary 3 and 5; the other nine use checked size forests/splits. |
| 30 | 24 at $z$ | All `{2,4}` at the new 114-digit prime. At 2, the output has a proved 218-digit prime; at 4 a second exact split closes. |
| 30 | 60 at $z$ | All 40 valuations of 4637. At 1 the Euler prime is fixed; the two remaining supply debts price this case directly. |
| 30 | 22 at $z$ | **79 of 81** valuations of 461. The exact complement is **`{2,162}`**. Distinct subtrees include 13/13 at 6 (16-digit pivot) and 5/5 at 126 (pivot 5060037887). A separate argument below excludes every Euler exponent $\alpha\ge5$ in both remaining cells as well. |

The packet also preserves several additional strict subcells at first 8/second 1 and first 30/seconds 4 and 46. They must not be counted as complete. The supplement by itself therefore leaves first 8/second 1 and first 30/seconds 4,22,46. The separate whole-fiber and final joining claims belong to the integrating proof.

## Replay from repository root

```text
python -I -S -B StudyDec02/Main18/Replay.py --old
python -I -S -B StudyDec02/Main18/CheckHigher.py
python -I -S -B StudyDec02/Main18/EulerJoint.py 29 21 5
```

[Cold verifier](Replay.py) re-derives the affordable valuation domains and strict tails, checks every claimed child, certifies prime subjects with subject-linked ECPP plus deterministic 64-bit tests, and recomputes the exact integer size comparison by two implementations. `--old` also fully replays the byte-identified baseline partial packets. Without it the same files' digests and second-axis domains are checked, but their internal proof trees are not re-run. The [fast receipt](FastReplay.json) reports 216 strict size terminals, minimum floor 2400, and 1064 ECPP subjects in this increment. The [full receipt](Replay.json) additionally covers the historical partial packets. Equality of *decimal floors* never substitutes for the strict integer test.

## Two simultaneous supplies

For first 30/second $k$, every completion has exact residual demands
$\delta_t=30-v_t(\sigma(X))$, $\delta_z=k-v_z(\sigma(X))$, where $X$ is the already fixed prefix. Every residual prime power $p^a$ can be charged against its two contributions with each contribution capped at the corresponding entire debt. The product of those capped contributions still supplies the two debts, since their uncapped sums equal the exact debts. The size of the prefix is multiplied once, and no already fixed row is priced again.

For $p^a$ with $a<5099$, an axis prime $q\in\{t,z\}$ dividing $\sigma(p^a)$ has $p\not\equiv 1\pmod q$: otherwise $q\mid a+1$, impossible. The order $o>1$ of $p\bmod q$ divides $q-1$ and $a+1$; as $q>a+1$, lifting the exponent gives $v_q(\sigma(p^a))=v_q(p^o-1)$. A mixed supplier must therefore have $a+1$ divisible by both orders. Exponents above the cutoff are impossible since $3^{5099}>10^{2400}$. The check enumerates all orders and the residues lifted to every demanded power; it only discards a branch if the smallest positive representative already exceeds the strict size-deficit cutoff. A discarded composite fails a necessary Fermat test; no probable prime is asserted to be proved prime by that test.

* At $k=60$, $v_{4637}=1$ fixes the unique Euler prime. Every other atom is ordinary. [Joint pricing](Joint.py) finds no deficit at weights $(2,2)$ for debts $(29,59)$, hence $N\ge X t^{58}z^{118}>10^{2400}$.
* At $k=22$, debts are $(29,21)$. For an ordinary supplier the least exponent for a given order pair is $\mathrm{lcm}(o_1,o_2)-1$ (missing order taken as 1), provided that the orders are odd. For a possible Euler supplier with $\alpha\ge5$, use the least $\alpha\ge5$ congruent to 1 mod 4 with the requisite divisibility. At weights $(2,5)$ every atom pays in full: $N\ge X t^{58}z^{105}$, floor **2500**. The [separate all-order implementation](CheckHigher.py) uses different primitive generators, independent integer roots and reversed CRT; the [receipt](HigherReplay.json) records ordinary and Euler checks. This argument deliberately does **not** eliminate $\alpha=1$.
