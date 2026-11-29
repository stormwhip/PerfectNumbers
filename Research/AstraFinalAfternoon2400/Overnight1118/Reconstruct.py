"""Reconstruction of the (11,18) first-pivot domain and of the frozen forest
packets, plus exact partial lower bounds for the remaining first exponents.

Inputs (read-only, committed):
  Research/AstraFinalAfternoon2400/ElevenThirteen/Coverage.py        (domain logic)
  Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json
  Research/AstraFinalAfternoon2400/ElevenThirteen/Forests.json.gz
  Research/AstraFinalAfternoon2400/ElevenThirteen/Second-11-18-9.json.gz
  Research/AstraFinalAfternoon2400/ElevenThirteen/SupplementalPrimes.py
  Research/Session20261126/PivotCheck.py                             (second recurrence)
  Research/Nov25/Compose/Compose.py                                  (first recurrence)
  Research/AstraFinalAfternoon2400/Audit/Check11and13Forest.py        (independent DP)

Established here (exact integers):
  R1. sigma(11^18) = t = 6115909044841454629 is prime.
  R2. the exact first domain is 37 live exponents f = v_t(N), raw strict tail 127,
      equal to the frozen ForestCoverage data; the 15 accepted firsts are exactly
      the fibers present in Forests.json.gz.
  R3. the committed nested packet Second-11-18-9.json.gz is complete for the
      first exponent f = 9: one split base, all live children covered by forest
      leaves, and BOTH frozen lower recurrences give bounds strictly > 10^2400.
      Hence f = 9 is excluded and the residual set is 21 (not 22).
  R4. for each of those 21 residuals the mandatory (empty-forest) lower bound is
      exactly X*D with at most 1986 decimal digits (< 10^2400): closure needs a
      nonempty forest.  Trial division of D up to 10^6 gives small prime roots and
      strict but far-from-sufficient improved lower bounds, recorded exactly.
  R5. every accepted fiber also had X*D < 10^2400 and was closed only by a
      forest built from the (external) factor bank; the achieved gains are
      recorded per fiber from the frozen packets.

Run:  python -I -S -B -X int_max_str_digits=0 Reconstruct.py
"""
from functools import cache
from math import gcd, prod
from pathlib import Path
import gzip
import json
import sys

H = Path(__file__).resolve().parent
REPO = H.parents[2]
ELEVEN = REPO / "Research/AstraFinalAfternoon2400/ElevenThirteen"
sys.path[:0] = [str(ELEVEN),
                str(REPO / "Research/Session20261126"),
                str(REPO / "Research/Nov25/Compose")]

import Coverage                                        # noqa: E402
import PivotCheck                                      # noqa: E402
C = PivotCheck.C                                       # Compose
from SupplementalPrimes import CERT, prime_extra       # noqa: E402

B = Coverage.B
ORDER = Coverage.ORDER
P = 11
E = 18
Q = Coverage.PIVOTS[(P, E)]
BANS = ORDER[:ORDER.index(P)]
BANPROD = prod(BANS)
HEAD = 75
LIMIT = 10 ** 6


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


SMALL_PRIMES = primes_upto(LIMIT)


def floor10(n):
    assert n > 0
    return len(str(n)) - 1


# --------------------------------------------------------------------------- #
def section_1():
    t = Coverage.sigma(P, E)
    assert t == Q == 6115909044841454629
    assert Coverage.prime64(t)                     # deterministic < 2^64
    assert Coverage.prime(t)
    assert t % 4 == 1
    print(f"PASS R1 sigma(11^18) = {t} prime, 1 mod 4")
    return t


def section_2():
    live, tail, rejected = Coverage.domain(P, E)
    assert (len(live), tail) == (37, 127)
    frozen = json.loads((ELEVEN / "ForestCoverage.json").read_text(encoding="utf-8"))
    fr = frozen[f"{P}:{E}"]
    assert fr["pivot"] == Q
    accepted = fr["accepted"]
    remaining = fr["remaining"]
    assert sorted(accepted + remaining) == live
    assert len(accepted) == 15 and len(remaining) == 22
    assert fr["min_floor"] == 2401
    # the accepted fibers are exactly the packet keys
    pack = json.loads(gzip.decompress((ELEVEN / "Forests.json.gz").read_bytes()))
    rows = pack["rows"][f"{P}:{E}"]
    assert sorted(map(int, rows)) == accepted
    proof, _used = certifier(pack["ecpp"])
    # each frozen fiber is a valid forest with both recurrences > B
    for f in accepted:
        s = C.State([(P, E), (Q, f)])
        leaf = rows[str(f)]
        a, o, h = leaf["roots"], leaf["owners"], leaf["head"]
        C.validate_forest(s, a, o, h, proof)
        b1 = C.Forest(s, a, o, h).lower()[0]
        b2 = PivotCheck.exact_leaf([(P, E), (Q, f)], a, o, h)
        assert min(b1, b2) > B, (f, floor10(b1), floor10(b2))
    print(f"PASS R2 first domain 37 live (tail {tail}); frozen accepted 15 fibers "
          f"re-verified with both recurrences; residual 22")
    return dict(live=live, tail=tail, accepted=accepted, remaining=remaining)


# --------------------------------------------------------------------------- #
def certifier(book):
    """Primality from the packet ECPP book plus the frozen Pocklington tables."""
    used = set()

    @cache
    def proof(z):
        if z < 2 ** 64:
            assert Coverage.prime64(z)
            return True
        key = str(z)
        if key in book:
            assert key not in used
            used.add(key)
            cur = z
            for step in book[key]:
                assert step[0] == cur
                cur = C.pc.level(*step)
            assert Coverage.prime64(cur)
            return True
        if z in Coverage.POCK:
            return Coverage.prime(z)
        if z in CERT:
            assert prime_extra(z)
            return True
        raise AssertionError(("uncertified node", z))

    return proof, used


def children(rows, z):
    """Exact live child exponents of a split base z (strict monotone tail)."""
    s = C.State(rows)
    assert s.D % z == 0 and z not in s.rows and z not in s.bad
    c = C.valuation(s.D, z)
    f, p0, live = c, s.base, []
    while p0 <= B:
        new = [*rows, (z, f)]
        if Coverage.legal_prefix(new, s.bad):
            live.append(f)
        f += 1
        p0 *= z
    assert p0 > B and p0 // z <= B
    return live


def verify_nested(path):
    d = json.loads(gzip.decompress(path.read_bytes()))
    assert set(d) == {"row", "ecpp"}
    row = d["row"]
    assert (row["p"], row["e"]) == (P, E)
    f = row["f"]
    assert f in Coverage.domain(P, E)[0]
    proof, used = certifier(d["ecpp"])
    leaves = splits = 0
    floors = []

    def walk(prefix, tree):
        nonlocal leaves, splits
        state = C.State(prefix)
        assert not state.conflict and state.base <= B
        assert Coverage.legal_prefix(prefix, state.bad)
        if "split" in tree:
            assert set(tree) == {"split", "cases"}
            z = tree["split"]
            assert proof(z)
            ks = children(prefix, z)
            assert set(tree["cases"]) == set(map(str, ks)), "omitted live child"
            splits += 1
            for h in ks:
                walk([*prefix, (z, h)], tree["cases"][str(h)])
        else:
            assert set(tree) == {"roots", "owners", "head"}
            a = tree["roots"]
            o = tree["owners"]
            h = tree["head"]
            C.validate_forest(state, a, o, h, proof)
            b1 = C.Forest(state, a, o, h).lower()[0]
            b2 = PivotCheck.exact_leaf(prefix, a, o, h)
            assert min(b1, b2) > B, (f, floor10(min(b1, b2)))
            floors.append(floor10(min(b1, b2)))
            leaves += 1

    walk([(P, E), (Q, f)], row["tree"])
    assert used == set(d["ecpp"]), "unused ECPP entries"
    return f, splits, leaves, min(floors)


def section_3(dom):
    f9 = verify_nested(ELEVEN / "Second-11-18-9.json.gz")
    f, splits, leaves, fl = f9
    assert f == 9 and splits == 1 and leaves == 11 and fl == 2400
    # the closure of first 9 is already accepted in the frozen Astra ledger,
    # independently audited in Audit/NextBatchReceipt.md and replayed by
    # Audit/CheckNested11and13.py; the ForestCoverage.json "remaining" list is
    # the older pre-nested state.
    astra = json.loads((REPO / "Research/AstraFinalAfternoon2400/Results.json")
                       .read_text(encoding="utf-8"))["Entries"]
    ent = [e for e in astra if e.get("Key") == [P, E]]
    assert len(ent) == 16, len(ent)
    nested = [e for e in ent if e["Id"] == "11-18-9-nested-first"]
    assert len(nested) == 1
    assert nested[0]["Conditions"]["Exact"] == [[Q, 9]]
    assert nested[0]["Certificate"] == "ElevenThirteen/Second-11-18-9.json.gz"
    forests = [e for e in ent if e["Id"].endswith("-first-forest")]
    assert sorted(e["Conditions"]["Exact"][0][1] for e in forests) == dom["accepted"]
    receipt = (REPO / "Research/AstraFinalAfternoon2400/Audit/NextBatchReceipt.md"
               ).read_text(encoding="utf-8")
    assert '`(11,18)` first 9' in receipt
    residual = [x for x in dom["remaining"] if x != 9]
    assert residual == [1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28, 30,
                        33, 36, 40, 42, 46, 52]
    print(f"PASS R3 committed nested packet closes first exponent 9 "
          f"({splits} split, {leaves} forest leaves, min floor {fl}); frozen "
          f"ledger has 16 accepted (11,18) fibers); residual now {len(residual)}")
    return residual


# --------------------------------------------------------------------------- #
def section_4(residual):
    """Mandatory bounds and small-factor partial forests for every residual."""
    rows = []
    for f in residual:
        s = C.State([(P, E), (Q, f)])
        X, D = s.X, s.D
        mandatory = X * D
        base_empty1 = C.Forest(s, [], [], HEAD).lower()[0]
        base_empty2 = PivotCheck.exact_leaf([(P, E), (Q, f)], [], [], HEAD)
        assert base_empty1 == base_empty2 == mandatory
        # small prime factors of D by trial division
        rem, fac = D, []
        for p in SMALL_PRIMES:
            if rem % p == 0:
                h = 0
                while rem % p == 0:
                    rem //= p
                    h += 1
                fac.append((p, h))
        roots = [p for p, h in fac]
        if roots:
            C.validate_forest(s, roots, [], HEAD, Coverage.prime64)
            b1 = C.Forest(s, roots, [], HEAD).lower()[0]
            b2 = PivotCheck.exact_leaf([(P, E), (Q, f)], roots, [], HEAD)
            assert min(b1, b2) > mandatory
            improved = min(b1, b2)
        else:
            improved = mandatory
        rows.append(dict(f=f, X_digits=floor10(X), D_digits=floor10(D),
                         mandatory_digits=floor10(mandatory),
                         required_gain=2400 - floor10(mandatory),
                         small_roots=fac,
                         improved_digits=floor10(improved),
                         residual_cofactor_digits=floor10(rem) if rem > 1 else 0,
                         closed=False))
    assert all(r["mandatory_digits"] < 2400 for r in rows)
    assert all(r["improved_digits"] < 2400 for r in rows)
    best = max(rows, key=lambda r: r["improved_digits"])
    assert best["f"] == 52 and best["improved_digits"] == 1986, best
    print(f"PASS R4 residuals {len(rows)}: mandatory X*D <= 10^1986 < B; "
          f"small-factor forest bounds at most "
          f"10^{max(r['improved_digits'] for r in rows)} < B; no residual closes")
    return rows


def section_5(dom):
    """Accepted fibers needed the external factor bank: X*D < B for all of them."""
    pack = json.loads(gzip.decompress((ELEVEN / "Forests.json.gz").read_bytes()))
    rows = pack["rows"][f"{P}:{E}"]
    table = []
    for f in dom["accepted"]:
        s = C.State([(P, E), (Q, f)])
        md = floor10(s.X * s.D)
        leaf = rows[str(f)]
        b1 = C.Forest(s, leaf["roots"], leaf["owners"], leaf["head"]).lower()[0]
        b2 = PivotCheck.exact_leaf([(P, E), (Q, f)], leaf["roots"],
                                   leaf["owners"], leaf["head"])
        b = min(b1, b2)
        assert b > B
        table.append(dict(f=f, mandatory_digits=md, achieved=floor10(b),
                          gain=floor10(b) - md))
    assert all(t["mandatory_digits"] < 2400 for t in table)
    big = [t for t in table if t["gain"] > 100]
    print(f"PASS R5 accepted fibers: X*D < 10^2400 for all 15; frozen forests "
          f"achieve gains up to 10^{max(t['gain'] for t in table)} "
          f"(example f={max(table, key=lambda t: t['gain'])['f']})")
    return table


def main():
    data = {}
    data["pivot"] = section_1()
    dom = section_2()
    data["domain"] = dom
    residual = section_3(dom)
    data["residual"] = residual
    data["residual_bounds"] = section_4(residual)
    data["accepted_bounds"] = section_5(dom)
    print("RECONSTRUCT(11,18) PASS")
    return data


if __name__ == "__main__":
    main()
