"""Exact regressions for the arithmetic repaired after issue #31."""
from pathlib import Path
import runpy


H = Path(__file__).resolve().parent
entry = runpy.run_path(str(H / "Verify.py"))
entry["bind_repo"](H.parents[1])
sig = entry["sig"]
T = entry["T"]
valuation = entry["val_p"]
check = entry["no_linear_euler_divisor"]

assert valuation(sig(23, 10), 11) == 1
assert sig(23, 10) % 7 and sig(23, 10) % 19
assert entry["mult_order_mod_T"](313) == 91
assert entry["rebate_info"](313) == (91, 1, 91, 1)
assert valuation(sig(313, 181), T) == 1

# The exceptional divisor r of Phi_r must survive compatible CRT conditions.
assert not check(5, 1, 5, 5, order=5)
assert check(5, 1, 9, 100, order=5)

# Compare short progressions against enumeration, including exact valuation
# one at q and the rejection of an extra unit of T in q+1.
for m in (1, T, T**2):
    r = max(5, 2 * m - 1)
    for j in range(4):
        q = r + 4 * m * j
        for block in (q, q*q, 3*q, 15*q*q, q*(q+4*m)):
            lo, hi = r, r + 20*m
            expected = not any(
                block % d == 0 and block % (d*d) and (d + 1) % (m*T)
                for d in range(lo, hi+1, 4*m)
            )
            assert check(block, m, lo, hi) == expected

assert sig(3500201, 1) == 2 * 3 * 583367
assert sig(583367, 2) == 1231 * 4591 * 60217
assert sig(583367, 4) == 11 * 10528717963958615161331
print("(11,6) repair regressions: PASS")
