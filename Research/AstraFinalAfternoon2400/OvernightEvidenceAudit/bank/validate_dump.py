"""Exact-integer validation of bank/factor_dump.json WITHOUT the factor bank.

Runs on Windows or WSL with stdlib only:

    python -I -S -B -X int_max_str_digits=0 validate_dump.py

Every claim in the dump is re-derived from the frozen base/exponent data:
  * each dumped factor f (from bank key '<base> <d>') is checked to divide
    Phi_d(base) exactly with the recorded multiplicity, and the raw bank list in
    raw_query_results.json is checked to contain it that many times;
  * sigma(base^F) is recomputed as prod_{d | F+1} Phi_d(base) and compared with
    the dumped digits;
  * the compulsory residue D = sigma(X)/gcd(sigma(X), X) is recomputed exactly,
    the dumped factor list is divided out with exact integers, and the claimed
    remaining cofactor size / full factorization is verified.
This establishes the dump's arithmetic independently of the bank.  The bank
itself is only needed to re-run bank_dump.py (WSL, /home/storm/opn).
"""
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
ECPP = REPO / "Research/NightOrder/ECPP"

RESIDUAL = {
    "11,18": dict(root=11, root_exp=18, base=6115909044841454629,
                  fs=[1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28, 30,
                      33, 36, 40, 42, 46, 52]),
    "11,16": dict(root=11, root_exp=16, base=50544702849929377,
                  fs=[1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42,
                      46, 52, 60]),
    "31,2": dict(root=31, root_exp=2, base=331,
                 fs=[4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282]),
    "7,34": dict(root=7, root_exp=34, base=77192844961,
                 fs=[1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46,
                     52, 58, 60, 66, 72, 78]),
}
Z9 = 641963186899372033350364829221389409361        # committed (11,18) f=9 split
S25 = 239337374873                                 # committed (11,16) f=25 divisor
T = 6115909044841454629
T16 = 50544702849929377


def is_prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def sigma(p, a):
    return (p ** (a + 1) - 1) // (p - 1)


def phi(p, d):
    x = p ** d - 1
    for e in range(1, d):
        if d % e == 0:
            x //= phi(p, e)
    return x


def valuation(n, f):
    e = 0
    while n % f == 0:
        n //= f
        e += 1
    return e


def main():
    dump = json.loads((HERE / "factor_dump.json").read_text())
    raw = json.loads((HERE / "raw_query_results.json").read_text())
    checks = dict(fibers=0, blocks=0, factors=0, d_fully_factored=[], d_partial=0)
    for key, spec in RESIDUAL.items():
        assert str(spec["base"]) == dump["keys"][key]["base"]
        assert spec["fs"] == dump["keys"][key]["residuals"]
        rp = spec["root"] ** spec["root_exp"]
        A = sigma(spec["root"], spec["root_exp"])
        for fib in dump["keys"][key]["fibers"]:
            F = fib["F"]
            assert F in spec["fs"]
            base = spec["base"]
            # sigma from blocks
            sbase = 1
            for block in fib["blocks"]:
                d = block["d"]
                ph = phi(base, d)
                if block["phi_digits"] is not None:
                    assert len(str(ph)) == block["phi_digits"]
                sbase *= ph
                assert len(str(ph)) == block["phi_digits"] or d > 2000
                for fac in block.get("factors", []):
                    f = int(fac["f"])
                    e = fac["exact_mult"]
                    assert e >= 1
                    assert valuation(ph, f) == e, (key, F, d, f, e)
                    assert raw[f"{base} {d}"].count(f) == fac["bank_mult"]
                    if fac["status"] == "prime64":
                        assert is_prime64(f)
                    elif fac["status"] == "composite64":
                        assert not is_prime64(f)
                    else:
                        assert fac["status"] == "large-bank-claimed"
                        assert f >= 2 ** 64
                        h = sha256(str(f).encode()).hexdigest()[:24]
                        assert fac["in_repo_ecpp"] == (ECPP / (h + ".json.gz")).is_file()
                    checks["factors"] += 1
                checks["blocks"] += 1
            assert sbase == sigma(base, F), (key, F)
            assert len(str(sbase)) == fib["sigma_digits"]
            # compulsory residue D exactly
            X = rp * base ** F
            S = A * sbase
            D = S // gcd(S, X)
            dd = fib["D"]
            assert len(str(D)) == dd["digits"], (key, F, len(str(D)), dd["digits"])
            prod = 1
            for fac in dd["factors"]:
                f, e = int(fac["f"]), fac["e"]
                assert D % f ** e == 0, (key, F, f, e)
                prod *= f ** e
                if fac["status"] == "prime64":
                    assert is_prime64(f)
            rest = D // prod
            assert len(str(rest)) == dd["remaining_digits"] or rest == 1 and \
                dd["remaining_digits"] == 0
            assert dd["remaining_is_one"] == (rest == 1)
            if rest == 1:
                assert prod == D
                checks["d_fully_factored"].append(f"{key}:f={F}")
            else:
                checks["d_partial"] += 1
            checks["fibers"] += 1
    # first-level keys: every returned factor divides Phi_d(base) exactly
    fl_checks = 0
    for qk, item in dump["first_level_keys"].items():
        base_s, d_s = qk.split()
        base, d = int(base_s), int(d_s)
        facs = raw[qk]
        assert item["n_factors"] == len(facs)
        ph = phi(base, d)
        for fac in item.get("factors", []):
            f = int(fac["f"])
            assert valuation(ph, f) == fac["exact_mult"], qk
            assert ph % f == 0
            fl_checks += 1
    # anchors tying the bank protocol to committed discoveries
    assert raw["11 19"] == [T]
    assert len(str(sigma(11, 18))) == len(str(T))
    assert Z9 in raw[f"{T} 5"] and phi(T, 5) % Z9 == 0
    assert S25 in raw[f"{T16} 2"] and phi(T16, 2) % S25 == 0
    assert 13 in raw["3 3"] and phi(3, 3) == 13
    assert 797161 in raw["3 13"] and phi(3, 13) == 797161
    # (7,34)'s base must be absent from every queried key
    assert not any(v for k, v in raw.items() if k.startswith("77192844961 "))
    summary = dict(
        fibers=checks["fibers"], blocks=checks["blocks"],
        factors=checks["factors"], first_level_factor_checks=fl_checks,
        d_fully_factored=sorted(checks["d_fully_factored"]),
        d_partial=checks["d_partial"],
        anchor_checks=5,
        bank_absent_bases=["77192844961 (7,34)"],
        dump_sha256=sha256((HERE / "factor_dump.json").read_bytes()).hexdigest(),
        raw_sha256=sha256((HERE / "raw_query_results.json").read_bytes()).hexdigest(),
    )
    (HERE / "validation_summary.json").write_text(
        json.dumps(summary, indent=1, sort_keys=True), encoding="utf-8")
    print(f"PASS validate_dump: {checks['fibers']} fibers, "
          f"{checks['blocks']} cyclotomic blocks, {checks['factors']} bank "
          f"factors with exact multiplicities, {fl_checks} first-level factor "
          f"checks")
    print(f"  D fully factored for {len(checks['d_fully_factored'])} fibers: "
          f"{checks['d_fully_factored']}")
    print(f"  D partially factored for {checks['d_partial']} fibers; "
          f"(7,34) base absent from the bank")
    print("VALIDATE PASS")


if __name__ == "__main__":
    main()
