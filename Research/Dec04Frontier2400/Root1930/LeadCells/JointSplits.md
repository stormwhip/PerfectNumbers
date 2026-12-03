# Whole second cells via exact multi-receiver splits

For `f=12` the compulsory second receiver is `130027`. The compulsory output from `T^12` forces the (distinct) primes `854308671269` and `17970716453`, so split first on the actual exponent of one and, whenever needed, of the other. Further splitting is adaptive and always uses a prime dividing the exact unmet output. [The verifier](JointSplits.py) reconstructs every child from the same parent, enumerates *all* affordable powers, and only then compares to the certificate's child keys. Any exponent beyond the integral size boundary is unaffordable; a local failed terminal never licenses pruning a whole child.

For an odd-valuation leaf let `X` be the assigned input, `D` the unabsorbed odd output. For each distinct certified unassigned `p` listed with odd `v_p(D)`, the minimum even height requires one extra `p`. If Euler already fixed, all such extra factors must be paid; otherwise grant the largest among eligible `p≡1 mod 4` back once. This gives a strict integral bound with no assumption on the unfactored part of `D`. Other leaves use the [multi-receiver price](ManyTargets.py) on their exact state, and pay for a potential linear Euler and its unique supplier only once.

* [12/80](JointSplits/F12_80.json) — 8 full splits, 12 odd-valuation and 123 multi-receiver terminals, no open child. The least price has decimal floor 2400: the verifier uses strict `>10^2400`, **not** a decimal-floor comparison.

* [12/82](JointSplits/F12_82.json) — 9 full splits, 12 odd-valuation and 159 multi-receiver terminals; least decimal price floor 2404, no open child. Together these two distinct cells reduce the former 55 to 53 (`1+32+20`).

Run from the root, Python stdlib only: `python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/LeadCells/JointSplits.py`.
