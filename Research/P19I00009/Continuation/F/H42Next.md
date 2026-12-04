# Additional certified h42 prefixes

These checks extend the separate [h42 partial refinement](H42.md); none claims a whole h42 proof. Here `L=2879327920921` is the primary mandatory owner already verified in that refinement.

* **`v_L=5`**: [checker](H42FiveCheck.py), [receipt](H42FiveReceipt.json). Fixed Euler at `L` and exact multiplicative abundance force `v₃=2`. The mandatory `3922790083` has 20 admissible heights; 11 force locally banned small prime factors, eight fail the fixed-Euler bank after exact support bans, and the final height 46 contradicts abundance.
* **`v_L=9`**: [checker](H42Nine.py), [receipt](H42NineReceipt.json). Of 21 admissible heights of `3922790083`, seven violate exact abundance, one has a mandatory owner without admissible height, and 13 fail exact guarded price or parity. All selected factors are checked locally; the unfactored residue is not used.
* **`v_L=12`**: [checker](H42Twelve.py), [receipt](H42TwelveReceipt.json). The fully certified `σ(L¹²)` forces a 146-digit prime with unique exponent two. Its one leaf has strict bank floor 3046 and empty interior, named exterior, free exterior and carrier sets.

Together with the original partial refinement these close 25 of 31 admissible primary heights. The exact unresolved primary set is `[1,2,6,8,10,16]`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H42FiveCheck.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H42Nine.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H42Twelve.py --check
```
