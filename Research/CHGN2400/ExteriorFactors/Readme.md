# Two exact q10 cells from independently certified exterior factors

The [standard-library replay](Replay.py) excludes an odd perfect `N≤10^2400` with exact components `19^46`, `Q46^10`, `4098026841288271^f`, and `23^h`, where `Q46=(19^47−1)/18`, separately for `(f,h)=(10,232)` and `(12,212)`. No Euler placement or neighboring-cell outcome is assumed.

| Exact cell | Nonlinear roots | Wide linear calls | Direct probes | h212 / h210 lattice / h210 direct / later clipped bands | Raw linear exterior before → after |
|---|---:|---:|---:|---:|---:|
| f10.h232 | 1,180 | 61 | 28 | 366 / 0 / 3 / 0 | 9,039,798,193,832 → 0 |
| f12.h212 | 1,180 | 80 | 389,147 | 733 / 174 / 8 / 34 | 14,996,396,036,154,407,395,818 → 0 |

For f10, FactorDB's [507-bit tail response](https://factordb.com/api?query=229561804018810014148790862975403046567835193177450515384949505740349241563447871811374865071174538197251490355102747946725681005248742393198017071201219) suggested `263294751611` and `141193246350353947949`, both of exact valuation one. The large remainder is not assumed prime. For f12, the [306-bit response](https://factordb.com/api?query=102723598971950716119794027723110952816235059371748192378970953794698784656560603233170480643) suggested `351156543156995844791`, `12689965311931555366531418920750153`, and `23052022067431050825264764433875832941`. The verifier independently strips all prime factors and checks exact multiplicities, block products and distinct supports. Database responses are discovery hints only. The [offline ECPP chains](Primes.jsonl) (1, 1, 2 and 3 rows for the four large primes; SHA-256 `d3f3a9aa2641fe727d9439d16139dba1e17742170b5cd217b1bf60b3fc6e932a`) are replayed by [BigPrime.py](../../ProofTreeV22/BigPrime.py). The remaining listed prime is checked by deterministic MR64.

Both nonlinear lanes pass exactly. The internal linear scan uses authenticated historical divisor certificates and direct enumeration. For f12.h212, later witnesses come exclusively from h208, h204 and h198; their original coordinates and proofs are checked, and only actual overlaps in identical block/modulus/residue coordinates count. f10.h232 uses only the [h212/h210 archives](../../ProofTreeV22/Lattice210.py). Neither closure requires new lattice tiles, probabilistic primality, or any h184 witness. Both cold replays took about 5.5 seconds total. In the frozen Dec02/V22 inventory with the known alternate receipts, f10 has **111** remaining scoped heights (136 − 24 − 1) and f12 has **102** (122 − 16 − 4). No row or parent is closed.

```text
python -I -S -B Research/CHGN2400/ExteriorFactors/Replay.py 232 212
```
