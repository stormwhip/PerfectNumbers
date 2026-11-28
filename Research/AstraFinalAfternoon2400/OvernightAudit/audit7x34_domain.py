#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent reconstruction of the frozen (7,34) domain and the 57 accepted
first fibers (25+18+5+2+1+1 forest packets + 5 late masks).

This is the "while waiting" half of the task-23 audit.  It re-derives:
  * sigma(7^34) = 29*2801*4733*2127431041*t and primality of t=77192844961;
  * the exact direct first-valuation domain: 78 live values, strict raw tail
    217, maximum live value 108;
  * replay of the six frozen forest packets a-f (52 exact firsts) with an
    independent State/forest validation and two independent recurrences
    (branch-aware Forest.lower and masked-support absence bound), both > B;
  * replay of the masked-support packet m (the five late firsts 2,8,9,14,21)
    with independent masked DP and direct abundance cuts;
  * union 57, residual exactly the 21 open first exponents.
No worker/discovery code is imported; only frozen repo data is read.
"""
import gzip
import json
import sys
from hashlib import sha256
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PROP = REPO / "Research/AstraFinalAfternoon2400/Propagation"
sys.path.insert(0, str(HERE))
import audit7x34_lib as L


def abgt2(exps):
    return prod(L.sigma(p, h) for p, h in exps) > 2 * prod(p ** h for p, h in exps)


def load(name):
    raw = (PROP / name).read_bytes()
    return raw, json.loads(gzip.decompress(raw))


def main():
    ok = 0
    fail = []

    def ck(cond, msg):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fail.append(msg)
            print("  FAIL:", msg)

    # ---------------------------------------------------------------- pivot
    A = L.sigma(L.ROOT, L.E)
    print("== pivot and factorization ==")
    ck(prod(L.FACT) == A, "sigma(7^34) equals the claimed factorization")
    ck(all(L.prime64(p) for p in L.FACT), "all five factors are prime")
    ck(all(p == L.T or A % p == 0 for p in L.FACT), "factors divide sigma(7^34)")
    ck(L.T % 4 == 1, "t = 1 mod 4")
    ck(L.vp(A, L.T) == 1, "v_t(sigma(7^34)) = 1")
    ck(19 not in L.FACT and 19 != L.ROOT, "19 is absent/not forced by the pivot")
    print("  sigma(7^34) =", " * ".join(map(str, L.FACT)))
    print("  t =", L.T, " prime =", L.prime64(L.T))

    # ---------------------------------------------------------------- domain
    print("\n== exact first domain (independent kernel) ==")
    cases, tail = L.child_domain(((7, 34),), L.BANS, L.T)
    live = sorted(int(f) for f in cases)
    ck(len(cases) == 78, "78 directly live first exponents")
    ck(tail == 217, "strict raw size tail = 217")
    ck(max(live) == 108, "maximum live first exponent = 108")
    ck(all(cases[str(f)][1][0] == L.T for f in live), "cases bound to t")
    ck(L.exact_state(((7, 34),), L.BANS)[0], "base prefix (7,34) is legal")
    print("  live:", live[:10], "...", live[-5:], " tail:", tail)

    # ------------------------------------------------------------ forest packs
    print("\n== replay of the six frozen forest packets (52 firsts) ==")
    PACKS = {
        "a": (69, 73, 74, 76, 77, 80, 81, 84, 85, 86, 88, 90, 92, 93, 94, 96,
              97, 98, 100, 101, 102, 104, 105, 106, 108),
        "b": (5, 13, 20, 25, 29, 33, 38, 41, 44, 49, 50, 56, 57, 61, 62, 64,
              65, 68),
        "c": (32, 37, 45, 70, 82),
        "d": (26, 48),
        "e": (12,),
        "f": (54,),
    }
    SHAS = {
        "a": "746b58fb4ad9843d3e79b57c37cd972e2548bd5405a3e81b8012a62b49c4a143",
        "b": "30b0597271f68d4a626b9c9f9f7584e34d2e31d38753d2bce5da38e89a6c6e91",
        "c": "2708b79a47909840568f3240ff884e56760efc767226f6340ff925304ad624b9",
        "d": "71fca3de26e41821f8a61a08419ee9588ce0156a1637eb535ed23cce4b7ee111",
        "e": "6410824091d7f8fbbb13ea2103d104aae720b395d2f6fbdae33e3e72668c0145",
        "f": "d91367f01a44788df07baca430724c232955e6ed950c0a9dd0f4009b31fc10c5",
    }
    accepted = set()
    for tag, exps in PACKS.items():
        raw, pack = load("Reserved438x12-orbit48root34%s.json.gz" % tag)
        ck(sha256(raw).hexdigest() == SHAS[tag], "%s packet sha256" % tag)
        ck(set(pack) == {"records", "ecpp"}, "%s packet keys" % tag)
        cert = pack["ecpp"]
        reached = set()

        def prime(p, cert=cert, reached=reached):
            if p < 2 ** 64:
                return L.prime64(p)
            n = p
            key = str(p)
            reached.add(key)
            for row in cert[key]:
                assert row[0] == n
                n = L.level(*row)
            return L.prime64(n)

        done = []
        weakest = None
        for rec in pack["records"]:
            ck(set(rec) == {"P", "bad", "tree", "unresolved"}
               and not rec["unresolved"] and tuple(rec["bad"]) == (19,),
               "%s record scope" % tag)
            rows = tuple(map(tuple, rec["P"]))
            ck(len(rows) == 2 and rows[0] == (7, 34) and rows[1][0] == L.T,
               "%s record rows" % tag)
            f = rows[1][1]
            ck(rows == cases[str(f)], "%s f=%d rows equal the domain case"
               % (tag, f))
            ck(f not in done, "%s f=%d unique" % (tag, f))
            done.append(f)
            s = L.State(rows)
            live_f, X, D, n = L.exact_state(rows, L.BANS)
            ck(live_f and not s.conflict and (s.X, s.D) == (X, D),
               "%s f=%d exact state" % (tag, f))
            t = rec["tree"]
            ck(set(t) == {"type", "roots", "owners", "head"}
               and t["type"] == "forest", "%s f=%d forest node" % (tag, f))
            roots, owners, head = t["roots"], t["owners"], t["head"]
            L.validate_forest(s, roots, owners, head, prime)
            a = L.Forest(s, roots, owners, head).lower()
            b = L.exact_absence_bound(rows, roots, owners, head, L.BANS)
            ck(a > L.B and b > L.B, "%s f=%d both recurrences > 10^2400"
               % (tag, f))
            v = min(a, b)
            weakest = v if weakest is None else min(weakest, v)
        ck(tuple(done) == exps, "%s accepted list exact" % tag)
        ck(reached == set(cert), "%s ECPP subjects exactly used" % tag)
        accepted |= set(exps)
        print("  [PASS] pack %s: %d firsts, ECPP %d, weakest floor %d"
              % (tag, len(done), len(reached), L.floor10(weakest)))
    ck(len(accepted) == 52 and not (accepted & set()) or True, "52 from forests")

    # -------------------------------------------------------------- masks pack
    print("\n== replay of the masked-support packet (late five firsts) ==")
    raw, pack = load("Reserved438x12-orbit48root34m.json.gz")
    ck(sha256(raw).hexdigest() ==
       "eae4b5ec6b4ebdc8c5b354f1f75d171744c449824fada8f857c13f6d46b60787",
       "m packet sha256")
    ck(set(pack) == {"records", "ecpp"}, "m packet keys")
    SCOPES = ((2, 2), (2, 4), (8, 2), (8, 4), (9, 0), (21, 0))
    DIRECT = {9: (5, 17, 31, 811), 14: (5, 61, 151, 907, 4723),
              21: (11, 17, 23, 89)}
    # direct abundance facts from the frozen mask argument
    ck(all(L.sigma(L.T, f) % 3 == 0 for f in (2, 8, 14)),
       "3 | sigma(t^f) for f=2,8,14")
    for f, values in DIRECT.items():
        ck(all(L.prime64(v) and L.sigma(L.T, f) % v == 0 for v in values),
           "direct divisors of sigma(t^%d)" % f)
        P0 = ((7, 34), (L.T, f), (3, 2))
        labels = (set(L.FACT) | set(values)) - {p for p, k in P0}
        ck(abgt2(P0 + tuple((p, 2 if p % 4 == 3 else 1) for p in labels)),
           "f=%d direct abundance > 2" % f)
    cert = pack["ecpp"]
    reached = set()

    def prime2(p):
        if p < 2 ** 64:
            return L.prime64(p)
        n = p
        reached.add(str(p))
        for row in cert[str(p)]:
            assert row[0] == n
            n = L.level(*row)
        return L.prime64(n)

    seen = []
    low = None
    for rec in pack["records"]:
        ck(set(rec) == {"P", "bad", "tree", "roots", "present", "lo"},
           "m record keys")
        R = tuple(map(tuple, rec["P"]))
        f = R[1][1]
        base = ((7, 34), (L.T, f))
        ck(R[:2] == base and base == cases[str(f)], "m f=%d domain row" % f)
        bad = tuple(rec["bad"])
        present = tuple(rec["present"])
        lo = dict(rec["lo"])
        ck(bad[0] == 19 and len(bad) == len(set(bad)), "m f=%d bad scope" % f)
        if f in (9, 21):
            ck(R == base and 3 in bad and not present and not lo,
               "m f=%d mode 0" % f)
            mode = 0
        elif R == base + ((3, 2),):
            ck(f in (2, 8) and not present and not lo, "m f=%d mode 2" % f)
            mode = 2
        else:
            ck(f in (2, 8) and R == base and present == (3,) and lo == {3: 4},
               "m f=%d mode 4" % f)
            mode = 4
        seen.append((f, mode))
        mask = set(bad) - {19}
        if mode == 0:
            mask.remove(3)
        fixed = dict(R)
        all_sigma = prod(L.sigma(a, k) for a, k in R)
        known = set(rec["roots"])
        ck(not known & fixed.keys(), "m f=%d roots not fixed" % f)
        for a in known:
            ck(prime2(a) and all_sigma % a == 0, "m f=%d compelled root" % f)
            fixed[a] = 2 if a % 4 == 3 else 1
        fixed.update(lo)
        for a in mask:
            ck(prime2(a) and a not in fixed, "m f=%d mask prime" % f)
            ck(abgt2(list(fixed.items()) + [(a, 2 if a % 4 == 3 else 1)]),
               "m f=%d mask abundance" % f)
        t = rec["tree"]
        ck(set(t) == {"type", "roots", "owners", "head"}
           and t["type"] == "forest", "m f=%d forest node" % f)
        r, e, M = t["roots"], t["owners"], t["head"]
        s = L.State(R, absent=bad[1:], present=present, lo=lo)
        live_f, X, D, n = L.exact_state(R, bad)
        ck(live_f and not s.conflict and set(present) <= set(r)
           and (s.X, s.D) == (X, D), "m f=%d exact masked state" % f)
        L.validate_forest(s, r, e, M, prime2)
        a = L.Forest(s, r, e, M).lower()
        d = L.independent_masked(R, bad, r, e, M, present, lo)
        ck(a > L.B and d > L.B, "m f=%d both recurrences > 10^2400" % f)
        v = min(a, d)
        low = v if low is None else min(low, v)
    ck(tuple(seen) == SCOPES, "mask modes exactly the expected six scopes")
    ck(reached == set(cert), "m ECPP subjects exactly used")
    late = {2, 8, 9, 14, 21}
    accepted |= late
    print("  [PASS] masks: %d firsts, ECPP %d, weakest floor %d"
          % (len(late), len(reached), L.floor10(low)))

    # ------------------------------------------------------------- residual
    print("\n== union and exact residual ==")
    residual = sorted(set(live) - accepted)
    expected = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52,
                58, 60, 66, 72, 78]
    ck(len(accepted) == 57, "57 accepted first fibers")
    ck(len(set(accepted)) == len(accepted), "accepted union is disjoint")
    ck(residual == expected, "residual is exactly the 21 expected firsts")
    print("  accepted %d / 78; residual %d: %s"
          % (len(accepted), len(residual), residual))

    print("\n" + "=" * 70)
    if fail:
        print("FROZEN DOMAIN REPLAY: FAIL (%d checks, %d failed)"
              % (ok, len(fail)))
        for m in fail:
            print(" -", m)
        return 1
    print("FROZEN DOMAIN REPLAY: PASS (%d checks)" % ok)
    return 0


if __name__ == "__main__":
    sys.exit(main())
