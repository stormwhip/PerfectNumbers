# h70 exact subbranch (12,14) excluded

The scope is `v_854308671269=12` and `v_25745632823=14` in the original h70 cell. [H70Child14.py](H70Child14.py) authenticates eleven distinct primes and checks that their product is the complete `σ(25745632823^14)`. The largest factor has 79 decimal digits. Two factors have offline [ECPP chains](Packets/H70Child14Primes.json); the other nine are within the deterministic 64-bit test. No factorization or probable-prime test is required on replay.

With the whole new output peeled, the remaining anonymous block decimal floors are `433,349,131`, with parity top-ups `10001` each. The exact two target gaps remain `(11,69)`. The named and unnamed nonlinear Euler tests exclude all their cases; there is no anonymous interior linear pairing and no exterior linear coordinate under the single-row budget with compulsory payments. Thus the whole exact subbranch `(12,14)` closes.

Intersect with the [preceding split complement](H70Lower.md): the owner height 12 now has exact secondary complement **`{2,4,6,8,10,12}`**. Its sibling child `(12,12)` remains OPEN: trial factoring the corresponding output found `13` and a 124-digit composite, not a complete authenticated factorization. Primary height 12 and the original h70 cell both remain OPEN.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H70Child14.py --check
```
