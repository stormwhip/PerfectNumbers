# Exact paid-square experiment on A's anchor2/x12 D2 child

Scope only: `f=2,h=6,anchor=2,pivot=719850697^12`, with A's D2 square and its surviving secondary square both fixed. The defining bases in [the replay](Anchor2D2.py) coincide with those in A's anchor2/x12 hybrid. This packet does not rerun A's complete sibling stock trees and does not promote its parent to closed.

The replay authenticates the individual prime chains with [the four selected local certificates](Anchor2D2Registry.json). It directly reconstructs the exact fully factored output at each of the preceding two fixed sources:

- `sigma(719850697^12)=306463·4687039969951093·1478243295823077539672966479·D`;
- `sigma(D²)=3·19·37·12570529·10797109159·1187962900783·620028665425835620056541·Q`.

In particular `12570529` is a genuine distinct owner that was not priced by the original D2 hint list. The paid comparator also adds `15901,38167,38239`, which are exact verified factors of the anchor-square output. All listed owner bases are stripped before anonymous placement, then only their actual compatible ordinary top-ups are charged. The 115-digit cofactor of `sigma(Q²)` after dividing out `3·19·277` remains unfactored: a bounded unpaid local ECM probe (90 curves at `30,000 / 300,000`) returned no factor. This is a discovery log, **not** a primality, roughness or no-factor proof.

The bounded factor replay recomputes the exact product and pairwise gcd of the surviving fixed-output blocks; it does not assume any anonymous factorization. It removes exactly the product of the four additional owners from the anonymous fixed mass, and [the cold factor receipt](Anchor2D2FactorsReceipt.json) verifies 14→18 named owners and anonymous fixed mass 569→548 digits. The matched original price completed with named-Euler/anonymous nonlinear floor 2450 and raw floor 2474 on the six return targets. The stronger paid placement run was stopped after exceeding 21 CPU minutes without a receipt, so no exterior or whole-child exclusion is claimed. The two nonunit blocks have 433 and 115 digits, respectively. A single ordinary emitter can overlap at most one and cannot borrow the mass or required parity top-up of the other. The 115-digit block's exact prime order is three after excluding the prime index, so internal linear Euler feasibility also has a separate positive cofactor CRT check. External order/CRT failure and named/nonlinear price are kept as separate alternatives.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/Anchor2D2.py --flavor factors
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/D/Anchor2D2.py --flavor baseline
```
