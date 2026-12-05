# h52 analytical continuation

The old authenticated `P38` reserve cut is supplied by [Mid](Mid.py). The [primary replay](Cut52.py) verifies 23 additional exponents and leaves `[1,2,4,6,10]` at prime `854308671269`. For all of these scopes, the small prime `153717609251` is verified as an actual `Φ53(130027)` divisor rather than assumed to be a complete factorization. The following nested replays reduce the primary complement further:

| Replay | Primary height completely excluded | Exact primary remainder |
|---|---:|---|
| [P6](Close52V6.py) | 6 | `[1,2,4,10]` |
| [P1](Close52V1.py) | 1 | `[2,4,10]` |
| [P4](Close52V4.py) | 4 | `[2,10]` |

P6 uses the large compulsory factor of `σ(P^6)`, then jointly prices four live receivers at its lowest affordable height. P1 fixes the Euler prime: all its 21 secondary heights are covered, including tertiary spectra of 13 and 4 at the two hardest children. P4 uses an exact 11-height secondary split and, at its square, an exact 16-height tertiary split; its toughest square and quartic use fully authenticated factorizations and a prepaid bank. [H52Narrow](H52Narrow.py) includes bounded discovery modes; a timeout, guard or nonempty role is not a proof.

Run each checker under `python -I -S -B -X int_max_str_digits=0`. No assertion here closes `(12,52)` as a whole.
