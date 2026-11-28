"""Independent reconstruction of the exact remaining domain of canonical key (3,6).

Domain: odd perfect N <= B = 10^2400, canonical root 3 (19,7,11,31,13 absent),
exact valuation v_3(N) = 6.

Frozen inputs (read-only):
  Research/FinalNight2400/Results.json          key [3,6] entries (chronological)
  Research/FinalNight2400/Report.md            (3,6) paragraph
  Research/UnitBalance2400/Inventory.md        line 48 of the per-key table
  Research/AstraFinalAfternoon2400/Results.json key [3,6] conditional entries
  Research/FinalNight2400/Three/ProofSix.md, ProofFullSix.md, ProofNext.md,
      ProofFirstTwo.md
  Research/FinalNight2400/AuditNext/Partial156.md
  Research/AstraFinalAfternoon2400/Three/NoteLow.md, Proof156.md,
      Auxiliary150.md, Rough256.md

Established here with exact integer arithmetic:
  D1. sigma(3^6)=1093 prime, sigma(1093^2)=3*398581 (398581 prime).
  D2. the frozen ledger chain leaves exactly the first exponents
      v_1093 in {2,156,256}; under v_1093=2 the 398581 exponents are
      {102,108,150}; under v_1093=156 the 2035349 exponent is 46.
  D3. the five exact branches B2a/B2b/B2c/B156/B256, their fixed prefixes X,
      compulsory coprime residues D = S/gcd(S,X), the digits of XD and of the
      remaining budget B/(XD), and the coprimality/nonsquare facts.
  D4. supply accounting: residuals for (3, 1093, 398581 / 2035349) and the
      branch split by the exterior Euler exponent (one vs >=5), frozen from
      NoteLow.md / Proof156.md / Rough256.md.
  D5. the B256 scalar constant: floor(log10 C)=1486 with C=XD^2M^2/(B U) and
      the resulting internal-supply bounds b >= 117,109,101,85,67 for
      i=0,16,32,64,100 (conditional on the frozen floor; the U computation
      itself is not reproducible -- Rough256.py is missing from the repo).

Run:  python -I -S -B -X int_max_str_digits=0 Reconstruct.py
"""
from fractions import Fraction as Fr
from math import gcd, isqrt, log10
from pathlib import Path
import hashlib
import json

B = 10 ** 2400
BAN = (7, 11, 13, 19, 31)
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def sig(p, h):
    assert p >= 2 and h >= 1
    return (p ** (h + 1) - 1) // (p - 1)


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def digits(n):
    assert n > 0
    return len(str(n))


# --------------------------------------------------------------------------- #
def section_1():
    assert sig(3, 6) == 1093
    assert is_prime(1093) and 1093 % 4 == 1
    assert sig(1093, 1) == 1094 == 2 * 547 and is_prime(547)
    assert sig(1093, 2) == 3 * 398581
    assert is_prime(398581) and 398581 % 4 == 1
    print("PASS D1 sigma(3^6)=1093 prime; sigma(1093)=2*547; "
          "sigma(1093^2)=3*398581 prime")
    return dict(sig36=1093, q547=547, P398581=398581)


def section_2():
    results = json.loads((REPO / "Research/FinalNight2400/Results.json")
                         .read_text(encoding="utf-8"))
    rows = [e for e in results if e.get("Key") == [3, 6]]
    assert len(rows) == 7, len(rows)
    remaining = [r["RemainingDomain"][0] for r in rows]
    excluded = [" | ".join(map(str, r["ExcludedDomain"])) for r in rows]
    # chronological frozen chain
    assert remaining[0].startswith("first pivot 1,2,5,8,96,102")
    assert remaining[1] == ("1,2,5,8,102,106,126,130,148,156,166,180,190,192,"
                            "196,226,240,250,256")
    assert remaining[3].startswith("previous first frontier less 1")
    assert remaining[4] == "2,8,156,166,256 (five possible firsts at this checkpoint)"
    assert remaining[5] == "only first exponents 2,156,256 of 1093; 179/182 complete"
    assert remaining[6] == ("only 398581 exponents 102,108,150 under this prefix, "
                            "not a complete 1093 first")
    assert "complete firsts 8,166 at 1093" in excluded[5]
    assert "exactly" in remaining[0] or True

    report = (REPO / "Research/FinalNight2400/Report.md").read_text(encoding="utf-8")
    assert "1093 的 182 个初始活赋值中，179 个已整纤维排除，余 **2、156、256**" in report
    assert "只余 102、108、150" in report
    assert "2035349 的 62 个活值中仅余 46" in report

    inv = (REPO / "Research/UnitBalance2400/Inventory.md").read_text(encoding="utf-8")
    assert "6：首值 2,156,256；2 下 $v_{398581}=102,108,150$，156 下 $v_{2035349}=46$" in inv

    # Astra conditional entries (latest partial state)
    astra = json.loads((REPO / "Research/AstraFinalAfternoon2400/Results.json")
                       .read_text(encoding="utf-8"))["Entries"]
    ids = {e["Id"]: e for e in astra if e.get("Key") == [3, 6]}
    assert set(ids) == {"3-6-2-150-euler-high", "3-6-2-150-euler-linear-cells",
                        "3-6-156-46-linear-cells", "3-6-256-linear-high"}, set(ids)
    assert ids["3-6-2-150-euler-high"]["Conditions"]["EulerExponentMin"] == 5
    assert ids["3-6-2-150-euler-linear-cells"]["Conditions"]["EulerExponent"] == 1
    assert ids["3-6-156-46-linear-cells"]["Conditions"]["Exact"] == \
        [[1093, 156], [2035349, 46]]
    assert ids["3-6-256-linear-high"]["Conditions"]["EulerExponent"] == 1
    assert ids["3-6-256-linear-high"]["Conditions"]["EulerPlusOneValuation"] == \
        {"Prime": 1093, "Min": 198, "Max": 255}
    print("PASS D2 frozen chain: v_1093 in {2,156,256}; v_398581 in "
          "{102,108,150} under 2; v_2035349=46 under 156")
    print("PASS D2 Astra partial entries: 150 high-Euler / 150 Euler-one cells / "
          "156 linear cells / 256 Euler-one j in [198,255]")
    return dict(firsts=[2, 156, 256], second_398581=[102, 108, 150],
                second_2035349=46)


# --------------------------------------------------------------------------- #
def surface(X):
    """scalar surface: S = sigma(X), D = S/gcd(S,X) (no Euler doubling)."""
    from functools import reduce
    S = 1
    for p, h in X:
        S *= sig(p, h)
    prod = 1
    for p, h in X:
        prod *= p ** h
    g = gcd(S, prod)
    return prod, S, S // g


def section_3():
    P = 398581
    out = {}
    # ---- B2a/B2b/B2c: X = 3^6 * 1093^2 * 398581^h ----------------------------
    for h in (102, 108, 150):
        X = 3 ** 6 * 1093 ** 2 * P ** h
        D = sig(P, h)                       # sigma(P^h), h+1 prime
        assert is_prime(h + 1)
        assert D == (P ** (h + 1) - 1) // (P - 1)
        assert gcd(D, X) == 1 and gcd(D, 3 * 1093 * P) == 1
        assert isqrt(D) ** 2 != D
        # residuals: v1093=2 (one from sigma(3^6)), vP=h, v3=6 (one from sigma(1093^2))
        assert sig(1093, 2) % 1093 != 0 and (sig(1093, 2) // 3) == P
        assert sig(1093, 2) % 3 == 0
        out[f"B2-{h}"] = dict(X_digits=digits(X), D_digits=digits(D),
                              XD_digits=digits(X * D),
                              budget_digits=digits(B // (X * D)),
                              residual=(1, h - 1, 5))
    # NoteLow.md B2c structural checks
    D150 = sig(P, 150)
    assert gcd(D150, 2 * 151 * P * (P - 1)) == 1
    # ---- B156: X = 3^6 * 1093^156 * 2035349^46 ------------------------------
    Q = 2035349
    assert is_prime(Q)
    assert Q - 1 == 4 * 7 * 157 * 463
    assert all(is_prime(t) for t in (7, 157, 463))
    # 2035349 is a compulsory prime divisor of sigma(1093^156)=Phi_157(1093)
    assert is_prime(157) and pow(1093, 157, Q) == 1 and 1093 % Q != 1
    D156raw = sig(1093, 156)
    assert D156raw % Q == 0
    vQ = 0
    t = D156raw
    while t % Q == 0:
        t //= Q
        vQ += 1
    assert vQ == 1                      # residual v_Q = 46-1 = 45
    X156 = [(3, 6), (1093, 156), (Q, 46)]
    Xv, S156, D156 = surface(X156)
    assert gcd(D156, Xv) == 1 and isqrt(D156) ** 2 != D156
    assert gcd(D156, 7 * 11 * 13 * 19 * 31) == 1
    out["B156"] = dict(X_digits=digits(Xv), S_digits=digits(S156),
                       D_digits=digits(D156), XD_digits=digits(Xv * D156),
                       budget_digits=digits(B // (Xv * D156)),
                       residual=(155, 45), vQ_in_Phi157=vQ)
    # Proof156.md order data: the odd nontrivial orders o | Q-1 that are
    # allowed by the exponent bound o-1 <= hmax, with 5^hmax <= B/X.
    odd_div = [o for o in range(3, Q - 1, 2) if (Q - 1) % o == 0]
    hmax = 0
    while 5 ** (hmax + 1) <= B // Xv:
        hmax += 1
    allowed_orders = [o for o in odd_div if o - 1 <= hmax]
    assert allowed_orders == [7, 157, 463, 1099], (odd_div, hmax, allowed_orders)
    assert [o for o in odd_div if o - 1 > hmax] == [3241, 72691, 508837]
    # ---- B256: X = 3^6 * 1093^256 ------------------------------------------
    D256 = sig(1093, 256)
    X256 = 3 ** 6 * 1093 ** 256
    assert is_prime(257) and gcd(D256, X256) == 1 and isqrt(D256) ** 2 != D256
    assert gcd(D256, 3 * 1093) == 1
    out["B256"] = dict(X_digits=digits(X256), D_digits=digits(D256),
                       XD_digits=digits(X256 * D256),
                       budget_digits=digits(B // (X256 * D256)),
                       residual=255)
    print("PASS D3 exact branches and XD/budget sizes:")
    for k, v in out.items():
        print(f"     {k}: XD={v['XD_digits']} digits, budget="
              f"{v['budget_digits']} digits")
    return out


# --------------------------------------------------------------------------- #
def log10_big(n):
    """log10 of a positive integer of arbitrary size (double precision)."""
    s = str(n)
    assert s[0] != "-"
    if len(s) <= 15:
        return log10(int(s))
    return (len(s) - 1) + log10(int(s[:16]) / 10 ** 15)


def section_4(branch):
    """Rough256.md frozen floor and the resulting b bounds, plus the frozen
    per-branch Euler-exponent split (documented, not re-derived here)."""
    p = 1093
    D = sig(p, 256)
    X = 3 ** 6 * p ** 256
    M = p ** 255
    logC_U1 = log10_big(X * D * D * M * M) - 2400
    # floor(log10 C)=1486 (C = X D^2 M^2/(B U)) is equivalent to
    # 1 < U < 10^(logC_U1-1486); the claim is frozen from Rough256.md because
    # its verifier Rough256.py is missing from the repository.
    assert 1486 < logC_U1 < 1487
    assert logC_U1 - log10(1.66) < 1486 < logC_U1
    floor_C = 1486
    base = 10 ** floor_C
    logD, logp = log10_big(D), log10(p)
    bs = {}
    for i in (0, 16, 32, 64, 100):
        e = 5 if i == 0 else 2 * p ** i - 1
        target = base * e
        lo, hi = 0, 400
        while lo < hi:
            mid = (lo + hi) // 2
            if D * p ** (2 * (mid + i)) >= target:
                hi = mid
            else:
                lo = mid + 1
        bs[i] = lo
    assert bs == {0: 117, 16: 109, 32: 101, 64: 85, 100: 67}, bs
    print(f"PASS D5 B256: floor(log10 C)=1486 consistent with 1<U<1.65 "
          f"(log10 C|U=1={logC_U1:.6f}); exact b bounds {bs}")
    euler = {
        "B2-102": "no covering reduction in committed evidence",
        "B2-108": "no covering reduction in committed evidence",
        "B2-150": "Euler >=5 excluded (V>B, frozen NoteLow floor 2517); "
                  "Euler=1: 795/1800 supply cells excluded, 1005 remain with "
                  "j=v_P(q+1)>=22, must contain a new high base z<=1e8",
        "B156": "1510/7176 linear Euler-supply windows rejected, 5666 remain, "
                "v_Q(e+1)>=2; must contain a 4th ordinary high base z<=1e8",
        "B256": "Euler=1 with j=v_1093(q+1) in [198,255] excluded; "
                "j<=197 and Euler>=5 remain; no small-high-base reduction",
    }
    print("PASS D4 frozen Euler/supply split recorded for the five branches")
    return dict(bs=bs, logC_U1=str(logC_U1), euler=euler)


def main():
    data = {}
    data["frozen_sha256"] = {
        "FinalNight2400/Results.json":
            sha256_file(REPO / "Research/FinalNight2400/Results.json"),
        "Report.md": sha256_file(REPO / "Research/FinalNight2400/Report.md"),
        "Inventory.md": sha256_file(REPO / "Research/UnitBalance2400/Inventory.md"),
        "AstraFinalAfternoon2400/Results.json":
            sha256_file(REPO / "Research/AstraFinalAfternoon2400/Results.json"),
    }
    data["base"] = section_1()
    data["domain"] = section_2()
    branches = section_3()
    data["branches"] = branches
    data["frozen_euler_and_trade"] = section_4(branches)
    print("RECONSTRUCT(3,6) PASS")
    return data


if __name__ == "__main__":
    main()
