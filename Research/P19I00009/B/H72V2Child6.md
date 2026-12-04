# h72 primary height two: secondary 6 role-only cut

[H72V2Child6.py](H72V2Child6.py) regenerates the [exact split](H72V2Split.md) for `Q=40043070799` and checks the full output row `σ(Q^6)=29·36541·52067·306377·L` with `L=243874902800824132301969276300415559788605636651`. The [source factor discovery](https://factordb.com/index.php?id=1100000000669625916) and [discovery for L−1](https://factordb.com/index.php?id=1100000004746738341) are not required for replay. The four small primes and all factors of the certified portion `F=2·5²·7·47·99571·16609217360135989` of `L−1` use deterministic 64-bit checks. The verifier checks `F²>L`, `F | L−1`, and the modular power and gcd conditions of Pocklington's theorem to certify `L`. It independently checks the complete sigma product, and all five demand valuations are exactly one.

The mass floor is 1926. Exact three-target price floors 2725 and 2291 exclude named/nonlinear Euler but do not close the unnamed linear class. No whole secondary height or h72 cell is excluded by this packet.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child6.py
```
