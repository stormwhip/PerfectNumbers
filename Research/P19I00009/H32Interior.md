# f=18, h=32: necessary interior Euler projection

[H32Interior.py](H32Interior.py) covers only fixed inputs `19^30,T^18,42409^32`. Exact two-target pricing excludes named Euler (including exponent one) and unnamed nonlinear Euler at a minimum floor 2508. No exterior linear exclusion is asserted. After peeling authenticated owners, the fixed demand separates into coprime blocks of indices 19, 3, 11, 33. Each block is coprime to its index, so an unnamed Euler prime dividing that block has cyclotomic order equal to the index.

For return mass `M`, a potential interior Euler prime satisfies `q≡−1 (mod M)` and `q≡1 (mod 4d)` in the block of index `d`; its exact complementary divisor satisfies `Z/q≡−Z (mod M)` and `Z/q≡1 (mod 2d)`. The exact solo price supplies an inclusive upper endpoint. The computation takes the shorter progression; a long progression is retained, and a short one is checked by actual divisibility and deterministic composite witnesses.

[Exact receipt](H32InteriorReceipt.json): all blocks from `42409^32` already give empty intervals. The 193 original conservative interior coordinates, all in the remaining peeled `Φ19(T)` block, reduce to **186** after 21,051 exact trial divisions; none of the tested coordinates had a retained candidate. The remaining maximum progression length has 153 digits. The whole h32 cell is still open.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H32Interior.py --check
```
