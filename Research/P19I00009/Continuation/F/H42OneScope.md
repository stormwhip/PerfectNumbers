# h42 L=1: independently checkable partial complement

This note concerns only the `v_L=1` prefix of the [h42 refinement](H42.md), where `L=2879327920921` supplies the fixed Euler component. The explicit `σ(L)=2·367·3922790083` is reproduced offline. The mandatory prime `Q=3922790083` has 26 admissible even heights, from 2 through 52, with first raw unaffordability at 106.

Three disjoint scoped verifiers suffice:

- [Upper partner](H42OneHigh.py): closes all 20 admissible heights at least 14. Heights 14 and 44 use exact abundance; the rest use fixed-Euler pricing or a compulsory parity mass.
- [Q4 binder](H42OneBind.py): split the fixed `σ(Q⁴)` at locally certified `C=65705632821897758529735619185541`. The six positive even heights from 4 to 14 all close directly. The height two has a second certified factor of `σ(C²)` with exactly four admissible heights `(2,4,6,8)`, all excluded. Hence 10 disjoint leaves close the `Q4` prefix.
- [Q8 binder](H42OneBind.py): locally verified `Φ9(Q)` yields a 51-digit mandatory owner with exact heights `(2,4,6,8)`; all four are closed by the fixed-Euler bank.

Once all three replay, the exact remaining Q heights are `[2,6,10,12]`. This does **not** close `v_L=1` or `h42`, and does not assign any probability or factorization premise to an unresolved residue.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H42OneHigh.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H42OneBind.py q4
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H42OneBind.py q8
```
