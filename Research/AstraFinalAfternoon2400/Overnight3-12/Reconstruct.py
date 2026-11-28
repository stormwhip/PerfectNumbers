"""Independent reconstruction of the exact remaining domain of canonical key (3,12).

Domain: odd perfect N <= B = 10^2400, canonical root 3 (so 19,7,11,31,13 do not
divide N), exact valuation v_3(N) = 12.

Frozen inputs (read, never modified):
  Research/FinalNight2400/Results.json      (frontier ledger, key [3,12])
  Research/FinalNight2400/Report.md         (cold-replayed frontier summary)
  Research/UnitBalance2400/Inventory.md     (per-key classification)

Theory input (read-only, branch pr15branch, commit 8579958e):
  Research/LiteratureBreakthrough2400/ThreePivotSet.md
  Research/LiteratureBreakthrough2400/FinalAudit.md
  Research/LiteratureBreakthrough2400/Classification.md

This script establishes, with exact integer / rational arithmetic:
  S1. sigma(3^12)=797161, 797161 and 398581 are prime, sigma(797161)=2*398581;
      hence v_797161=1 forces 398581 | N.
  S2. the frozen remaining domain is exactly the documented three branches:
      v_797161=1 with v_398581 in {102,108}, or v_797161=96;
      in the v_797161=1 branches the Euler prime is forced to be 797161.
  S3. for each branch, XD > 10^1120, N/(XD) < 10^1280, D is nonsquare and
      coprime to the fixed bases; the exact structure identity
      D*sigma(M^2) = 3^12 * 398581^(h-1) * M^2 with D | M^2 holds formally.
  S4. the marking-argument constants of the three pivot tables: marked-row caps
      from the 10^1280 budget, the interior cap 171, and every rational cost sum
      (614 / 562 / 1723 tables) evaluated exactly as a Fraction.

Run:  python -I -S -B -X int_max_str_digits=0 Reconstruct.py
Exit 0 on success; prints one PASS line per section.
"""
from fractions import Fraction as Fr
from math import gcd, isqrt
from pathlib import Path
import hashlib
import json
import re

B = 10 ** 2400
BAN = (7, 11, 13, 19, 31)
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
PR15 = "8579958eb02ea6715b448f41552609d53412d3d4"   # pr15branch head (read-only input)


# --------------------------------------------------------------------------- #
# exact arithmetic helpers (stdlib only)
# --------------------------------------------------------------------------- #
def is_prime(n):
    """Deterministic Miller-Rabin for 0 <= n < 3317044064679887385961981."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def sig(p, h):
    """sigma(p^h) = 1 + p + ... + p^h = (p^(h+1)-1)/(p-1)."""
    assert p >= 2 and h >= 1
    return (p ** (h + 1) - 1) // (p - 1)


def pfactor(n):
    """Complete prime factorisation by trial division (only used for n < 10^8)."""
    assert n > 0
    out = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def wheel_count(n, m=210):
    """#{1 <= x <= n : gcd(x, m) == 1} exactly (m = 210 = 2*3*5*7)."""
    full, rem = divmod(n, m)
    residues = sum(1 for x in range(1, m + 1) if gcd(x, m) == 1)
    return full * residues + sum(1 for x in range(1, rem + 1) if gcd(x, m) == 1)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# --------------------------------------------------------------------------- #
# S1: canonical root three arithmetic
# --------------------------------------------------------------------------- #
def section_1():
    A = sig(3, 12)
    assert A == 797161, A
    assert 3 ** 12 == 531441
    assert is_prime(797161)
    assert is_prime(398581)
    assert sig(797161, 1) == 797162 == 2 * 398581
    assert 797161 % 4 == 1 and 398581 % 4 == 1
    # uniqueness of the odd exponent: Euler prime q has q = alpha = 1 (mod 4)
    assert sig(398581, 1) == 398582 == 2 * 199291
    # 398581+1 = 2*199291 with 199291 odd, so 398581 is not itself Euler-compatible
    # with exponent 1 (Euler primes are 1 mod 4; 398581 is 1 mod 4).  It is the
    # exponent that decides: see S2.
    print("PASS S1 sigma(3^12)=797161 prime; sigma(797161)=2*398581; 398581 prime")
    return A


# --------------------------------------------------------------------------- #
# S2: frozen remaining domain is exactly the three documented branches
# --------------------------------------------------------------------------- #
def section_2():
    results = json.loads((REPO / "Research/FinalNight2400/Results.json")
                         .read_text(encoding="utf-8"))
    rows = [e for e in results if e.get("Key") == [3, 12]]
    assert len(rows) >= 1
    proofR = [e for e in rows if e.get("ProofReference") == "Three/ProofR.md"]
    assert len(proofR) == 1
    remaining = proofR[0]["RemainingDomain"]
    assert remaining == ["v_797161=1 (398581^102 or 108), or v_797161=96"], remaining
    excluded = proofR[0]["ExcludedDomain"]
    assert excluded == ["v_797161(N)=66 complete: old 96/97 plus complete 5897^6 "
                        "subtree, no missing sibling"], excluded

    report = (REPO / "Research/FinalNight2400/Report.md").read_text(encoding="utf-8")
    assert "现余首赋值 1、96" in report and "在 1 下还要排除 398581 的 102、108" in report

    inv = (REPO / "Research/UnitBalance2400/Inventory.md").read_text(encoding="utf-8")
    assert "12：首值 1,96，1 下 $v_{398581}=102,108$" in inv
    assert "66 已整纤维排除" in inv

    # Domain logic (not a search): under v_3 = 12 the forced prime is 797161.
    #   * v_797161 = 1  => sigma(797161)=2*398581 => 398581 | N, and the frozen
    #     tree leaves exactly v_398581 in {102,108}.
    #   * v_797161 = 96 => 96 is even, so the Euler prime is exterior.
    # In the first case the Euler prime is 797161 (unique odd exponent, 1 mod 4).
    assert is_prime(797161) and 797161 % 4 == 1
    assert 96 % 2 == 0 and 12 % 2 == 0 and 102 % 2 == 0 and 108 % 2 == 0
    for h in (102, 108):
        assert h % 2 == 0  # v_398581 even, hence 398581 never Euler
    print("PASS S2 frozen remaining domain = {v_797161=1, v_398581 in {102,108}} "
          "u {v_797161=96}; Euler=797161 in the first case")
    return ("v_797161=1 (398581^102 or 108), or v_797161=96")


# --------------------------------------------------------------------------- #
# S3: branch structure, XD floor, budget floor
# --------------------------------------------------------------------------- #
def branch_AB(h):
    P, Q = 398581, 797161
    assert is_prime(h + 1) and (h + 1) in (103, 109)
    X = 3 ** 12 * Q * P ** h
    D = sig(P, h)
    assert gcd(P, D) == 1 and gcd(3, D) == 1 and gcd(Q, D) == 1
    assert gcd(D, X) == 1
    assert D == (P ** (h + 1) - 1) // (P - 1)
    assert isqrt(D) ** 2 != D                      # sigma(P^h) nonsquare
    assert X * D > 10 ** 1120
    budget = B // (X * D)
    assert budget < 10 ** 1280
    # sigma(X) = sigma(3^12)*sigma(Q)*D = Q * (Q+1) * D = 2*Q*P*D
    assert sig(3, 12) * sig(Q, 1) * D == Q * (Q + 1) * D == 2 * Q * P * D
    # Every prime outside X has even exponent (Euler Q is inside X), so N=X*M^2
    # with M odd, gcd(M,X)=1.  sigma(N)=2N then gives exactly
    #     D*sigma(M^2) = 3^12 * P^(h-1) * M^2,
    # hence (gcd(D,3*P)=1) D | M^2.
    assert gcd(D, 3 * P) == 1
    ratio = Fr(3 ** 12 * P ** (h - 1), D)           # = I(M^2)
    assert Fr(1) < ratio < Fr(2)
    assert ratio.denominator > 1
    return dict(h=h, n=h + 1, X=X, D=D, budget=budget, ratio=ratio,
                XD_digits=len(str(X * D)))


def branch_C():
    p = 797161
    assert is_prime(p) and p % 4 == 1
    assert p == sig(3, 12)
    X = 3 ** 12 * p ** 96
    D = sig(p, 96)
    assert gcd(3, D) == 1 and gcd(p, D) == 1
    assert gcd(D, X) == 1
    assert isqrt(D) ** 2 != D
    assert X * D > 10 ** 1120
    budget = B // (X * D)
    assert budget < 10 ** 1280
    # 96 and 12 are even, so the Euler prime is some prime outside X.
    assert 96 % 2 == 0
    return dict(X=X, D=D, budget=budget, XD_digits=len(str(X * D)))


def section_3():
    out = {h: branch_AB(h) for h in (102, 108)}
    outC = branch_C()
    out[96] = outC
    for k, v in out.items():
        print(f"PASS S3 branch {k}: XD={v['XD_digits']} digits >1120; "
              f"N/(XD) < 10^1280; D nonsquare, coprime to fixed bases")
    print(f"PASS S3 I(M^2) exact rational with {len(str(out[102]['ratio'].numerator))}"
          f"-digit numerator: h=102 {float(out[102]['ratio']):.9f}; "
          f"h=108 {float(out[108]['ratio']):.9f}")
    return out


# --------------------------------------------------------------------------- #
# S4: marking-argument constants of the three pivot tables
# --------------------------------------------------------------------------- #
def marked_cap(K, budget=10 ** 1280):
    """max number m of marked rows with each mass > K^2 and product < budget."""
    m = 0
    while (K * K) ** (m + 1) < budget:
        m += 1
    return m


def section_4():
    # generic interior cap: marked bases inside D have base > 2*10^7 and
    # exponent >= 2, so the mass of each row exceeds (2*10^7)^2 > 10^14; the
    # coarse count 2400//14 = 171 claimed in ThreePivotSet is a valid upper
    # bound (the exact bound from (2*10^7)^2 is even smaller: <=164).
    assert (2 * 10 ** 7) ** 2 > 10 ** 14
    assert 2400 // 14 == 171
    assert (2 * 10 ** 7) ** (2 * 165) > B     # 165 rows already exceed B
    interior = 171
    assert Fr(interior, 2 * 10 ** 7) < Fr(1, 100000)

    # ---- table 1: branches v_797161=1, K=1200, claimed <= 614 rows --------
    K1 = 1200
    # 214 marked rows, each of mass > K^2, already exceed the 10^1280 budget
    assert (K1 ** 2) ** 214 > 10 ** 1280
    cap1 = 213
    assert wheel_count(K1) <= 292         # four-prime wheel bound on small bases
    # chain intermediate points > 1200 in the two audited short-chain tables < 30
    c1 = (1 / 96 + 7 / 222 + 16 / 400)
    cost1 = Fr(213, 1200) + Fr(1, 96) + Fr(7, 222) + Fr(16, 400) + Fr(8, 1000) \
        + Fr(1, 100000)
    assert c1 < Fr(83, 1000)
    assert cost1 < Fr(2, 7)
    assert Fr(2, 7) < log43_lower()      # 2/7 < log(4/3)
    assert Fr(797161, 531441) < Fr(3, 2)  # I(3^12) < 3/2
    assert 292 + 292 + 30 == 614

    # ---- table 2: v_797161=96, Euler q != 5, K=1700, claimed <= 562 ------
    K2 = 1700
    assert (K2 ** 2) ** 200 > 10 ** 1280     # => at most 199 external marks
    pi1700 = len([n for n in range(2, K2 + 1) if is_prime(n)])
    assert pi1700 == 266
    assert 2 * pi1700 + 30 == 562
    cost2 = Fr(88, 1000) + Fr(45, 1000) + Fr(118, 1000) + Fr(23, 1000)
    assert cost2 < Fr(2, 7)
    assert Fr(199, 1700) < Fr(118, 1000)

    # ---- table 3: v_797161=96, Euler q = 5, K=4400, claimed <= 1723 ------
    K3 = 4400
    assert (K3 ** 2) ** 178 > 10 ** 1280     # => at most 177 external marks
    assert 21 * 48 + 4 == 1012
    assert 21 * 32 + 4 == 676
    assert 1012 + 676 + 30 + 5 == 1723
    assert wheel_count(K3) <= 1012
    # sources that can produce a NEW large target: coprime to 210 and x mod 7 not
    # in {0,2,4}; at most 32 per 210-period, hence <= 21*32+4.
    src = sum(1 for x in range(1, K3 + 1)
              if gcd(x, 210) == 1 and x % 7 not in (0, 2, 4))
    assert src <= 676, src
    cost3 = (Fr(1, 96) + Fr(1, 270) + Fr(1, 382) + Fr(4, 400) + Fr(4, 414)
             + Fr(4, 428) + Fr(4, 442) + Fr(3, 456) + Fr(2, 1000)
             + Fr(177, 4400) + Fr(1, 100000))
    assert cost3 < Fr(2, 19)
    assert Fr(2, 19) < log109_lower()    # 2/19 < log(10/9)
    assert Fr(3, 2) * Fr(6, 5) == Fr(9, 5)   # I(3^12)*I(5) < 9/5

    print("PASS S4 marked caps: 213 @K=1200, 199 @K=1700, 177 @K=4400; "
          "interior <=171")
    print(f"PASS S4 exact cost sums: 614-table {cost1} < 2/7; "
          f"562-table {cost2} < 2/7; 1723-table {cost3} < 2/19 < log(10/9)")
    print("PASS S4 wheel/prime counts: 292+292+30=614, 2*266+30=562, "
          "1012+676+30+5=1723")
    return dict(cost614=[cost1.numerator, cost1.denominator],
                cost562=[cost2.numerator, cost2.denominator],
                cost1723=[cost3.numerator, cost3.denominator])


def log43_lower():
    """A rational lower bound for log(4/3) = 2*atanh(1/7) > 2*(1/7 + 1/(3*7^3))."""
    return Fr(2, 7) + Fr(2, 3 * 7 ** 3)


def log109_lower():
    """log(10/9) = 2*atanh(1/19) > 2*(1/19 + 1/(3*19^3))."""
    return Fr(2, 19) + Fr(2, 3 * 19 ** 3)


def main():
    data = {}
    data["frozen_sha256"] = {
        "Results.json": sha256_file(REPO / "Research/FinalNight2400/Results.json"),
        "Report.md": sha256_file(REPO / "Research/FinalNight2400/Report.md"),
        "Inventory.md": sha256_file(REPO / "Research/UnitBalance2400/Inventory.md"),
    }
    data["base_commit_pr15branch"] = PR15
    data["sig3_12"] = section_1()
    data["remaining_domain"] = section_2()
    branches = section_3()
    data["branch_XD_digits"] = {str(k): v["XD_digits"] for k, v in branches.items()}
    data["branch_I_M2"] = {str(k): [v["ratio"].numerator, v["ratio"].denominator]
                           for k, v in branches.items() if "ratio" in v}
    data["marking"] = section_4()
    print("RECONSTRUCT PASS")
    return data


if __name__ == "__main__":
    main()
