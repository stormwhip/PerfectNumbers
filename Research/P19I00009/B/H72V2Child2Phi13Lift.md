# h72 primary 2 / secondary 2: Φ13 exterior carrier excluded

[H72V2Child2Phi13Lift.py](H72V2Child2Phi13Lift.py) reconstructs the peeled `Φ13(T)` integer `Z` from the certified fixed demand and replays the [complete 22-window envelope](H72V2Child2Phi13.md). Every remaining candidate factorization must have `r=l+m·x`, `Z/r=c+m·y`, with `0≤x<n` and `0≤y<k` for the certified starting endpoints and progression lengths. The replay checks `(Z−lc)≡0 mod m` and `gcd(l,m)=1`.

Reducing the exact product modulo `m²` gives

```text
l·y + c·x ≡ (Z−lc)/m (mod m)
y ≡ a·x+b (mod m),  a=−c/l, b=((Z−lc)/m)/l mod m.
```

For `k<m`, an admissible `y` requires `(a·x+b) mod m < k`. Write `F(n,m,a,b)=Σ_{0≤x<n} floor((a·x+b)/m)`. The number of indices satisfying this necessary inequality is exactly `n−F(n,m,a,b+m−k)+F(n,m,a,b)`, since the difference of floors is one exactly when the residue is at least `k`. The integer Euclidean recursion computes the sum without iterating the window; the replay also checks signed floor sums exhaustively on a small domain.

**All 22 windows have count zero.** This proves exclusion of the `Φ13(T)` exterior carrier only. The `Φ73(130027)` exterior carrier is a separate proof obligation; this packet alone does not exclude the child or the h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child2Phi13Lift.py
```
