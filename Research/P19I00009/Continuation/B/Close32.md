# Whole secondary cell `(f,h)=(12,32)`

For `N ≤ 10^2400`, the seed `19^30·T^12·130027^32` is impossible. This closure does not extend the bound or cover any neighboring cell.

Replay with `python -I -S -B -X int_max_str_digits=0 Close32.py --check` in this directory. The [whole checker](Close32.py) includes the thirteen [prior stages](Close32.py#L10-L16), compares each subprocess's final JSON exactly to its frozen cold receipt, then composes the final eight-height scope. A verifier that already cold-runs those stages may execute `Close32.py --last` instead; its final JSON is deliberately typed as the last nested exclusion, not as a whole-cell receipt.

The forced initial owner `Q=1533581097468486062252155831669` has fourteen possible exponents. Its upper cover leaves `[2,4,6]`. The [Q² chain](H32Now.md) uses successively smaller forced owners, and its final `V⁶` stage authenticates the whole sigma product and prices zero surviving pairs. The other two branches use `G=39165545768153953831`; the final `Q⁶G⁶` excludes the remaining branch with receivers `(T,S,Q)`. For `Q⁴`, the G² subtree is complete, G⁸ is excluded after authenticating the full cubic factor, and G⁶ is reduced by a 22-height `P=854308671269` split to `P²` alone.

In the final `Q⁴G⁶P²` state, the independently ECPP-authenticated `D=393255722927713813442452896881` divides `σ(G⁶)` once in the current demand and has exact exponent spectrum `[1,2,4,5,6,8,9,10]`. D¹ fixes the Euler prime and a strict rational lower bound already has decimal floor 2556. The full factorizations of `σ(D²)` and `σ(D⁴)` are authenticated; D² has role-pair counts `[3562,0,0,0]`, 258 CRT shapes, and no surviving role. Higher D exponents all close by abundance or exact price/role exclusion. No timeout or incomplete window is counted.
