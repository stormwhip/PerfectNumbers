# h70 primary height 12: secondary height 12 excluded

[H70Child12Roles.py](H70Child12Roles.py) regenerates the [exact compulsory split](H70Lower.md) at `25745632823` with primary `854308671269^12`. It checks the two exact heights on their parent states and uses the three authenticated receivers `(T,130027,854308671269)` with exact gaps `(11,69,11)`. No complete factorization of the secondary output is needed; unresolved factors stay in the checked pairwise coprime peeled blocks rather than being treated as named primes.

The three-target price strictly excludes named and nonlinear Euler. The [interior verifier](H70Child12Interior.py) checks 2,543 return coordinates for each of the four peeled blocks, of cyclotomic indices `13,71,13,13` and decimal floors `433,349,131,123`. No reciprocal interval survives the first exact bounds, so the imported modulus-squared floor-sum test need not be invoked. No Euler coordinate satisfies the exterior size and price caps; the named, free, and all four compulsory-carrier exterior projections also return zero independently.

Thus **exact secondary height 12 is excluded**. With the separately replayed [higher secondary cuts](H70Lower.md) and [height 14](H70Child14.md), the secondary complement under primary height 12 is **`{2,4,6,8,10}`**. The primary height and the entire h70 cell remain open.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H70Child12Roles.py
```
