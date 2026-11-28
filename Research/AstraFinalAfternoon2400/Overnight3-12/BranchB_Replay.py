"""Baseline replay for the v_797161=96, v_398581=108 (= exact h=108) branch.

Two frozen claims are replayed:

 (1) Square-free-kernel bound.  D = Phi_109(398581) has square-free kernel K with
     K > 1.2*10^11.  Any K with D = K*g^2 satisfies K = 1 (mod 218) (all prime
     divisors of D are 1 mod 218, because 109 is prime, 109 does not divide
     398581 and 398581 != 1 mod 109) and K = D (mod 8) (g is odd, so g^2 = 1 mod
     8).  For every prime q the congruence K*z^2 = D (mod q) must be solvable for
     some z (non-units included).  These are necessary conditions only; the
     resulting bounded wheel is scanned exactly.  The wheel logic is the one in
     Research/AstraFinalAfternoon2400/Three/AuditKernel12.py (replayed here in
     local code, not imported); the C++/GMP wheel KernelRange.cpp could not be
     compiled on this machine (no gmpxx headers), so the stronger documented
     output of that binary is not claimed here.

 (2) The scalar trade inequality of Research/AstraFinalAfternoon2400/Three/
     KernelTrade12.py: with V the frozen scalar price of the same exact prefix,
     V * D * K > B * p^4 at the lower kernel endpoint K = 120000000001, which is
     the "at least three incoming Q-units from the D-support" conclusion.
     This step reuses the repository's frozen pricing kernel (Prices.price2),
     so it is a recomputation, not an independent reimplementation of the price.
     Research/FinalNight2400/Three/AtomTradeoff.py (cited by ProofAtoms.md for
     the sibling "b >= 2" conclusion at h=108) has never been committed to this
     repository and cannot be replayed; that conclusion is NOT used here.

Run:  python -I -S -B -X int_max_str_digits=0 BranchB_Replay.py
"""
from math import gcd, isqrt
from pathlib import Path
import sys

THREE = (Path(__file__).resolve().parents[1]) / "Three"

p = 398581
n = 109
U = 120_000_000_000          # kernel endpoint (strict lower bound is U+1)
KMIN = U + 1


def sieve_residues(D):
    """Exact CRT wheel of necessary square-kernel conditions, replicating the
    frozen AuditKernel12.py logic."""
    M = 8 * n
    allowed = [a for a in range(1, M + 1, 2 * n) if a % 8 == D % 8]
    for q in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        R = {x for x in range(q) if any(x * z * z % q == D % q for z in range(q))}
        nxt = []
        for a in allowed:
            for b in R:
                y = a + M * ((b - a) * pow(M, -1, q) % q)
                if y <= U:
                    nxt.append(y)
        M *= q
        allowed = nxt
        if M > U:
            break
    return sorted(set(allowed)), M


def main():
    D = (p ** n - 1) // (p - 1)
    assert isqrt(D) ** 2 != D
    assert gcd(D, 2 * p * n) == 1
    cands, M = sieve_residues(D)
    assert M > U
    bad = 0
    for r in cands:
        assert r % (2 * n) == 1 and r % 8 == D % 8
        if D % r == 0 and isqrt(D // r) ** 2 == D // r:
            bad += 1
    assert bad == 0, bad
    print(f"PASS BranchB square-kernel wheel: modulus {M} > endpoint {U}; "
          f"{len(cands)} bounded kernel candidates; no exact K*g^2 = D with "
          f"K <= {U}  =>  K >= {KMIN}")

    # ---- replay the frozen scalar trade (pricing kernel from the repository) --
    if str(THREE) not in sys.path:
        sys.path.insert(0, str(THREE))
    import Prices
    from CleanPrice import price2
    from Explore import CASES
    rows = CASES["12-1-108"]
    V, E = price2(rows, p)
    B = Prices.B
    X = 3 ** 12 * 797161 * p ** 108
    assert V * D * KMIN > B * p ** 4
    assert len(E) >= 0
    print(f"PASS BranchB trade replay: V*D*K > B*p^4 at K={KMIN} "
          f"(price V ~ 10^{Prices.floor10(V)}, losses={len(E)}); "
          f"=> at least three incoming Q-units must come from the D-support")
    print("BRANCHB REPLAY PASS")
    return dict(kernel_endpoint=U, kernel_modulus=M,
                kernel_candidates=len(cands), V_floor=Prices.floor10(V))


if __name__ == "__main__":
    main()
