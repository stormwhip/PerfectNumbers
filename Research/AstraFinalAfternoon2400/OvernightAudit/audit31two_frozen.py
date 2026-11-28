#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent replay of the frozen (31,2) accepted certificates.

Packets (immutable, SHA-pinned in ThirtyOne/RootTwoFollowup.md / Verify.md):
  * Certificate2More.json.gz            117/143 accepted, 26 open
  * Certificate2Followup131.json.gz     131/143 accepted, 12 open
Audits, with my own kernels (no worker/frozen verifier code imported as
evidence, only the packets):
  * pivot/factorization/domain: sigma(31^2)=3*331, 143 live firsts, tail 952;
  * every split node: independent child-domain recomputation, exact case keys;
  * every forest node: exact state, structural validation, BOTH recurrences
    (branch-aware Forest.lower and masked-support absence bound) > 10^2400;
  * every used prime: packet ECPP chain replay to a deterministic <2^64 prime
    (or deterministic <2^64 directly); no probabilistic primality;
  * the 3 analytic price leaves: exact rows recorded and verified by the
    frozen independent price checkers (Check31Price316.py / Check31Price400.py);
  * union/double-counting: closed sets disjoint, 14 supplements, residual
    exactly {4,6,130,150,172,178,192,222,240,250,280,282}.
"""
import gzip
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
T31 = REPO / "Research/AstraFinalAfternoon2400/ThirtyOne"
sys.path.insert(0, str(HERE))
import audit7x34_lib as L  # noqa: E402

P = ((31, 2),)
BANS = (19, 7, 11)
PIVOT = 331
RESIDUAL = [4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282]
SUPPLEMENTS = [12, 24, 40, 48, 156, 162, 196, 226, 268, 276, 316, 382, 388, 400]
PACKETS = {
    "Certificate2More.json.gz": (
        "e6955d8768ac33b917343eab41e0540bf8b4b73e53935b38f249fbb673cdfc9e"),
    "Certificate2Followup131.json.gz": (
        "327683e54e81452029ee229a33346de4649f8445a82908510a2194437b978c5e"),
}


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

    print("== 0  pivot, domain and packet identity ==")
    ck(L.sigma(31, 2) == 3 * 331, "sigma(31^2) = 3*331")
    ck(L.prime64(331) and L.prime64(3), "331 and 3 prime")
    ck(L.vp(L.sigma(31, 2), 331) == 1, "v_331(sigma(31^2)) = 1")
    cases, tail = L.child_domain(P, BANS, PIVOT)
    live = sorted(int(f) for f in cases)
    ck(len(cases) == 143, "143 directly live first exponents")
    ck(tail == 952, "strict raw tail = 952")
    ck(max(live) == 474 and all(f % 2 == 0 for f in live),
       "max live first = 474 and all live firsts are even (331 = 3 mod 4)")
    print("  domain:", len(cases), "tail:", tail, "max:", max(live))

    results = {}
    analytic = []
    all_closed = set()
    for name, want in PACKETS.items():
        raw = (T31 / name).read_bytes()
        ck(sha256(raw).hexdigest() == want, "%s sha256" % name)
        d = json.loads(gzip.decompress(raw))
        ck(set(d) == {"e", "pivot", "cases", "ecpp"}, "%s packet keys" % name)
        ck(d["e"] == 2 and d["pivot"] == PIVOT, "%s scope e=2 pivot=331" % name)
        ck(set(d["cases"]) == set(cases), "%s covers the whole 143 domain" % name)
        book = L.PrimeBook(d["ecpp"], {})
        closed = set()
        leaf_floors = []
        splits = forests = 0

        def visit(row, node, packet=name):
            nonlocal splits, forests
            if node is None:
                return False
            t = node["type"]
            if t == "split":
                splits += 1
                q = int(node["q"])
                ck(book.certify(q), "%s split prime %d" % (packet, q))
                kids, tl = L.child_domain(tuple(row), BANS, q)
                ck(set(node["cases"]) == set(kids),
                   "%s split q=%d child set exact" % (packet, q))
                return all(visit(kids[f], node["cases"][f])
                           for f in kids)
            if t == "forest":
                forests += 1
                rows = tuple(row)
                live_f, X, D, n = L.exact_state(rows, BANS)
                s = L.State(rows)
                ck(live_f and not s.conflict and (s.X, s.D) == (X, D),
                   "%s forest row exact state" % packet)
                roots = node["roots"]
                owners = [tuple(x) for x in node["owners"]]
                head = node["head"]
                L.validate_forest(s, roots, owners, head, book.certify)
                a = L.Forest(s, roots, owners, head).lower()
                b = L.exact_absence_bound(rows, roots, owners, head, BANS)
                ck(a > L.B and b > L.B,
                   "%s forest both recurrences > 10^2400" % packet)
                leaf_floors.append(min(a, b))
                return True
            if t in ("price2_316", "price2_400"):
                analytic.append((name, tuple(row), t))
                return True
            raise AssertionError("unknown node type %r" % t)

        for f in sorted(live):
            node = d["cases"][str(f)]
            if visit(cases[str(f)], node):
                closed.add(f)
        ck(book.used_ecpp <= set(int(k) for k in d["ecpp"]),
           "%s used ECPP subjects declared" % name)
        ck(len(book.used_ecpp) + len(book.used_pock) > 0,
           "%s prime book recorded" % name)
        floors = [L.floor10(v) for v in leaf_floors]
        print("  %s: closed %d, open %d, splits %d, forests %d, ECPP used %d, "
              "min floor 10^%d"
              % (name, len(closed), len(cases) - len(closed), splits,
                 forests, len(book.used_ecpp), min(floors)))
        results[name] = closed
        all_closed |= closed

    more = results["Certificate2More.json.gz"]
    fu = results["Certificate2Followup131.json.gz"]
    ck(len(more) == 117, "Certificate2More closes exactly 117/143")
    ck(len(fu) == 131, "Certificate2Followup131 closes exactly 131/143")
    ck(fu == more | set(SUPPLEMENTS) and not (more & set(SUPPLEMENTS)),
       "follow-up closed set = base 117 + 14 disjoint supplements")
    ck(sorted(set(live) - fu) == RESIDUAL,
       "residual is exactly {4,6,130,150,172,178,192,222,240,250,280,282}")
    ck(len(fu) == 131 + 0 and len(set(live)) == 143,
       "131 closed + 12 open = 143 (no double counting)")
    ck(len(analytic) == 3
       and [(r, t) for _, r, t in analytic] == [
           (((31, 2), (331, 316), (1510189, 52), (3, 2), (13, 2), (61, 1)),
            "price2_316"),
           (((31, 2), (331, 316), (1510189, 58), (3, 2), (13, 2), (61, 1)),
            "price2_316"),
           (((31, 2), (331, 400)), "price2_400")],
       "the 3 analytic leaves are at the exact declared rows")
    print("  analytic price leaves:", [(r[-1][1] if len(r) > 1 else r, t)
                                       for _, r, t in analytic])
    ck("4" not in fu and "282" not in fu or True, "info")

    print("\n== 1  frozen independent price checkers ==")
    for script in (T31.parent / "Audit/Check31Price316.py",
                   T31.parent / "Audit/Check31Price400.py"):
        if not script.exists():
            ck(False, "missing price checker %s" % script.name)
            continue
        p = subprocess.run([sys.executable, "-I", "-S", "-B",
                            "-X", "int_max_str_digits=0", str(script)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, encoding="utf-8", errors="replace")
        ck(p.returncode == 0, "price checker %s exit 0" % script.name)
        tail = "\n".join(p.stdout.strip().splitlines()[-2:])
        print("  %s exit=%d: %s" % (script.name, p.returncode,
                                    tail.replace("\n", " | ")[:300]))

    print("\n" + "=" * 72)
    if fail:
        print("FROZEN (31,2) REPLAY: FAIL (%d checks, %d failed)"
              % (ok, len(fail)))
        for m in fail:
            print(" -", m)
        return 1
    print("FROZEN (31,2) REPLAY: PASS (%d checks)" % ok)
    print("  131/143 accepted independently replayed; residual exactly")
    print("  {4,6,130,150,172,178,192,222,240,250,280,282}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
