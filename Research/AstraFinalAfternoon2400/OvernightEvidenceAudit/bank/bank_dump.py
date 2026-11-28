"""Dump the checkfacts-bank factorizations needed by the blocked first fibers.

Runs inside WSL (the bank lives at /home/storm/opn).  For each blocked key
((11,18), (11,16), (31,2), (7,34)) and each residual first exponent F this
script:

  1. queries the local data-v1 bank with the exact '<base> <d>' key protocol
     (bank_query.py) for every cyclotomic index d | F+1, d > 1;
  2. validates every returned integer by exact integer divisibility into
     Phi_d(base) and into sigma(base^F) (no probabilistic primality is used for
     the divisibility claims);
  3. reconstructs the compulsory residue D = sigma(X)/gcd(sigma(X), X) for the
     frozen exact prefix, strips the validated bank factors and small trial
     factors, and reports the remaining cofactor size;
  4. labels primality honestly: deterministic Miller-Rabin below 2^64, the
     presence/absence of an in-repo ECPP chain file for larger labels, and
     explicitly marks everything else as bank-claimed only;
  5. writes factor_dump.json + raw_query_results.json and a per-key summary.

The 54 first-level keys listed in ../../../OvernightEvidenceAudit/
factor_bank_recon.json are queried explicitly as well.

Usage (inside WSL): python3 bank_dump.py
"""
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bank_query as B

REPO = Path("/mnt/e/PerfectNumbers")
ECPP = REPO / "Research/NightOrder/ECPP"
OUT = HERE

# residual first exponents (frozen):
#  (11,18): ElevenThirteen/Nested.md
#  (11,16): Nested.md (18 values; the task brief's "16" is two fewer)
#  (31,2) : Astra/ThirtyOne receipts + UnitBalance Inventory
#  (7,34) : Root34LateReceipt.md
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
SMALL_TRIAL = 100000

# Exact factorizations of the root prefix A = sigma(root^root_exp), taken from
# the committed repository data (ElevenThirteen/Coverage.py FACTORS and
# UnitBalance2400/Inventory.md).  These are committed facts, not bank output;
# they are stripped from D exactly like bank factors (validated in bank_dump).
KEY_A_FACTORS = {
    "11,18": [6115909044841454629],                       # sigma(11^18) = t
    "11,16": [50544702849929377],                         # sigma(11^16) = t16
    "31,2": [3, 331],                                     # sigma(31^2) = 3*331
    "7,34": [29, 2801, 4733, 2127431041, 77192844961],    # sigma(7^34)
}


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


def prime_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


PRIMES = prime_upto(SMALL_TRIAL)


def sigma(p, a):
    return (p ** (a + 1) - 1) // (p - 1)


_CYCLO = {}


def phi(p, d):
    """Exact cyclotomic value Phi_d(p)."""
    if d == 1:
        return p - 1
    x = p ** d - 1
    for e in range(1, d):
        if d % e == 0:
            x //= phi(p, e)
    return x


def divisors_gt1(n):
    out = {n}
    for d in range(2, isqrt(n) + 1):
        if n % d == 0:
            out.add(d)
            out.add(n // d)
    return sorted(x for x in out if x > 1)


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def primality_label(n):
    if n < 2 ** 64:
        ok = is_prime64(n)
        return ("prime64", True) if ok else ("composite64", False)
    key = sha256(str(n).encode()).hexdigest()[:24]
    has_ecpp = (ECPP / (key + ".json.gz")).is_file()
    return ("large-bank-claimed", has_ecpp)


def valuation(n, f, cap=10 ** 6):
    """Exact valuation of f in n, capped for pathological repeats."""
    e = 0
    while e < cap and n % f == 0:
        n //= f
        e += 1
    return e


def strip_value(n, facs):
    """Divide n by facs exactly as far as possible; return (rest, {f: e})."""
    rest = n
    used = {}
    for f in sorted(set(facs)):
        e = valuation(rest, f)
        if e:
            rest //= f ** e
            used[f] = e
    return rest, used


def strip_small(n):
    out = {}
    for p in PRIMES:
        if n == 1:
            break
        if p * p > n:
            out[n] = out.get(n, 0) + 1   # n is prime here
            n = 1
            break
        if n % p == 0:
            e = valuation(n, p)
            n //= p ** e
            out[p] = e
    return n, out


def root_prefix(key, spec):
    root = spec["root"]
    e = spec["root_exp"]
    rp = root ** e
    A = sigma(root, e)
    return rp, A


def factor_entry(f, exact_mult, bank_mult, context_value):
    status, pcheck = primality_label(f)
    e = dict(f=str(f), bits=f.bit_length(), bank_mult=bank_mult,
             exact_mult=exact_mult, status=status,
             exact_divide=context_value % (f ** exact_mult) == 0)
    if status == "large-bank-claimed":
        e["in_repo_ecpp"] = bool(pcheck)
        e["acceptance"] = ("needs in-repo Pocklington/ECPP/Pratt chain; "
                           "bank label is discovery-only")
    else:
        e["in_repo_ecpp"] = False
        e["acceptance"] = "deterministic 64-bit primality" if pcheck else \
            "composite (should not occur in bank)"
    return e


def dump_fiber(bank, key, spec, F, raw_queries):
    base = spec["base"]
    ds = divisors_gt1(F + 1)
    blocks = []
    all_known = []
    for d in ds:
        qk = f"{base} {d}"
        facs = bank.lookup(qk)
        raw_queries[qk] = facs
        entry = dict(d=d, d_prime=is_prime(d), n_bank_factors=len(facs))
        if d <= 2000:
            ph = phi(base, d)
        else:
            ph = None
        entry["phi_digits"] = len(str(ph)) if ph is not None else None
        validated = []
        for f in sorted(set(facs)):
            bank_mult = facs.count(f)
            if ph is not None:
                exact = valuation(ph, f)
                assert exact >= 1, ("bank factor does not divide Phi_d", qk, f)
                validated.append(factor_entry(f, exact, bank_mult, ph))
                all_known.extend([f] * exact)
            else:
                validated.append(dict(f=str(f), bits=f.bit_length(),
                                      bank_mult=bank_mult, status="unchecked-d",
                                      acceptance="d too large for block check"))
        entry["factors"] = validated
        if not is_prime(d):
            # no bank block data expected for composite cyclotomic index;
            # record small trial factors of the exact block for completeness
            if ph is not None:
                rest, small = strip_small(ph)
                entry["composite_block_small_factors"] = {
                    str(p): e for p, e in sorted(small.items())}
                entry["composite_block_rest_digits"] = \
                    len(str(rest)) if rest > 1 else 0
                if rest > 1:
                    entry["composite_block_rest_prime64"] = (
                        is_prime64(rest) if rest < 2 ** 64 else None)
        blocks.append(entry)
    # exact sigma and compulsory residue
    S_base = sigma(base, F)
    rp, A = root_prefix(key, spec)
    key_facs = KEY_A_FACTORS[key]
    assert __import__("math").prod(key_facs) == A, (key, "committed A factors")
    assert all(A % f == 0 and is_prime64(f) for f in key_facs)
    X = rp * base ** F
    S = A * S_base
    g = gcd(S, X)
    D = S // g
    # strip committed A factors, then all validated bank factors + small primes
    rest, used_A = strip_value(D, key_facs)
    rest, used = strip_value(rest, all_known)
    rest, small = strip_small(rest)
    combined = {}
    for f, e in used_A.items():
        combined[f] = combined.get(f, 0) + e
    for f, e in used.items():
        combined[f] = combined.get(f, 0) + e
    for p, e in small.items():
        combined[p] = combined.get(p, 0) + e
    factors = []
    for f in sorted(combined):
        status, pcheck = primality_label(f)
        factors.append(dict(f=str(f), e=combined[f], bits=f.bit_length(),
                            status=status,
                            in_repo_ecpp=(pcheck if status ==
                                          "large-bank-claimed" else False)))
    return dict(key=key, base=str(base), F=F, sigma_digits=len(str(S_base)),
                blocks=blocks,
                D=dict(digits=len(str(D)),
                       bank_factor_exponents={str(f): e
                                              for f, e in sorted(used.items())},
                       bank_product_digits=len(str(D // rest)) if used else 0,
                       remaining_digits=len(str(rest)) if rest > 1 else 0,
                       remaining_is_one=rest == 1,
                       remaining_small_primes={str(p): e
                                               for p, e in sorted(small.items())},
                       remaining_large_prime64=(
                           is_prime64(rest) if 1 < rest < 2 ** 64 else None),
                       factors=factors,
                       fully_factored=rest == 1))


def dump_anchors(bank, raw_queries):
    """Semantic and committed-discovery anchors for the bank protocol."""
    t = 6115909044841454629
    t16 = 50544702849929377
    z9 = 641963186899372033350364829221389409361      # committed (11,18) f=9 split
    s25 = 239337374873                               # committed (11,16) f=25 divisor
    keys = ["11 19", "3 3", "3 13", "3 7", "331 5",
            f"{t} 5", f"{t} 17", f"{t16} 2", f"{t16} 13"]
    out = {}
    for qk in keys:
        fs = bank.lookup(qk)
        raw_queries[qk] = fs
        out[qk] = fs
    assert out["11 19"] == [t], out["11 19"]
    assert 13 in out["3 3"] and 797161 in out["3 13"]
    assert z9 in out[f"{t} 5"], "committed (11,18) f=9 split prime not in bank"
    assert s25 in out[f"{t16} 2"], "committed (11,16) f=25 divisor not in bank"
    # sigma(11^18) == t exactly; 331^5-1)/(330) factor check
    assert sigma(11, 18) == t
    assert (331 ** 5 - 1) // 330 % (5 * 37861 * 63601) == 0
    return out


def main():
    bank = B.Bank()
    raw_queries = {}
    out = dict(bank=dict(idx="/home/storm/opn/facts.idx",
                         dat="/home/storm/opn/facts.dat",
                         idx_size=B.IDX_SIZE, dat_size=B.DAT_SIZE,
                         n_entries=bank.n, stride=B.STRIDE,
                         key_semantics="key '<p> <d>' with d prime; values are "
                                       "prime factors (with multiplicity) of "
                                       "Phi_d(p) = sigma(p^(d-1))"),
               keys={}, first_level_keys={})
    # 1) the 54 first-level keys from the task-12 recon
    recon = json.loads((HERE.parent / "factor_bank_recon.json").read_text())
    first_keys = set()
    for k, spec in recon["queries"].items():
        for base, d in spec["query_pairs"]:
            first_keys.add(f"{base} {d}")
    fl = {}
    for qk in sorted(first_keys):
        facs = bank.lookup(qk)
        raw_queries[qk] = facs
        base_s, d_s = qk.split()
        d = int(d_s)
        item = dict(n_factors=len(facs), d_prime=is_prime(d))
        if facs:
            base = int(base_s)
            ph = phi(base, d)
            vals = []
            for f in sorted(set(facs)):
                exact = valuation(ph, f)
                assert exact >= 1, ("first-level factor invalid", qk, f)
                vals.append(factor_entry(f, exact, facs.count(f), ph))
            item["factors"] = vals
        fl[qk] = item
    out["first_level_keys"] = fl
    # 2) residual fibers
    for key, spec in RESIDUAL.items():
        fibers = []
        for F in spec["fs"]:
            fibers.append(dump_fiber(bank, key, spec, F, raw_queries))
        out["keys"][key] = dict(base=str(spec["base"]), root=spec["root"],
                                root_exp=spec["root_exp"],
                                residuals=spec["fs"], fibers=fibers)
    (OUT / "factor_dump.json").write_text(json.dumps(out, indent=1),
                                          encoding="utf-8")
    out["anchors"] = dump_anchors(bank, raw_queries)
    (OUT / "factor_dump.json").write_text(json.dumps(out, indent=1),
                                          encoding="utf-8")
    (OUT / "raw_query_results.json").write_text(
        json.dumps(raw_queries, sort_keys=True), encoding="utf-8")
    # summary
    print(f"bank: {bank.n} index entries, 1,322,332,128 B idx, "
          f"745,826,778 B dat")
    print(f"first-level keys: {len(fl)} queried, "
          f"{sum(1 for v in fl.values() if v['n_factors'])} non-empty")
    for key, spec in RESIDUAL.items():
        fs = out["keys"][key]["fibers"]
        withbank = sum(1 for x in fs if x["D"]["bank_factor_exponents"])
        closed = sum(1 for x in fs if x["D"]["remaining_is_one"])
        cover = [len(str(len(x["D"]["bank_factor_exponents"]))) for x in fs]
        print(f"{key}: {len(fs)} residual fibers; with bank factors "
              f"{withbank}; D fully covered {closed}; "
              f"remaining digits range "
              f"{min(x['D']['remaining_digits'] for x in fs)}.."
              f"{max(x['D']['remaining_digits'] for x in fs)}")
    print("WROTE factor_dump.json raw_query_results.json")


if __name__ == "__main__":
    main()
