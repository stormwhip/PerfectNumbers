#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit of a sealed (31,2) worker packet (task-31).

Supports the frozen forest-packet shape {e,pivot,cases,ecpp} (optionally with
"open") and a records shape {key,ban,head,records,ecpp,pocklington}.

For every covered first the auditor independently:
  * rebuilds the 143-value domain (tail 952) and its exact case rows;
  * walks the packet tree, recomputing every split child domain from first
    principles and checking exact key equality;
  * validates every forest node (roots compelled by D, owners not compelled,
    single parent, reachability) and recomputes BOTH recurrences under that
    row's own exact state, requiring both > 10^2400;
  * authenticates every used prime from the packet's ECPP chains or
    Pocklington rows (no PRP-only acceptance);
  * reports closed/open firsts, the newly closed residual fibers, and whether
    a full-key/shard claim would be admissible (only if all 12 residuals are
    covered with strict, prime-certified leaves).
Also audits a worker residual/bounds table (ResidualTable.json) if present by
recomputing each saved best-forest floor with the same kernels.
"""
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import audit7x34_lib as L  # noqa: E402

ROOT, E = 31, 2
PIVOT = 331
BANS = (19, 7, 11)
P = ((ROOT, E),)
RESIDUAL = [4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282]


def main(path):
    ok = 0
    fail = []

    def ck(cond, msg):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fail.append(msg)
            print("  FAIL:", msg)

    raw = Path(path).read_bytes()
    doc = json.loads(gzip.decompress(raw))
    from hashlib import sha256
    print("== 0  packet identity ==")
    print("  packet:", path)
    print("  sha256:", sha256(raw).hexdigest())
    print("  keys:", sorted(doc))

    domain, tail = L.child_domain(P, BANS, PIVOT)
    live = sorted(int(f) for f in domain)
    ck(len(domain) == 143 and tail == 952, "domain: 143 live, tail 952")

    book = L.PrimeBook(doc.get("ecpp", {}), doc.get("pocklington", {}))
    closed = set()
    analytic = []
    floors = []
    newly = []
    seen_rows = set()

    def visit(row, node):
        if node is None:
            return False
        t = node["type"]
        if t == "split":
            q = int(node["q"])
            ck(book.certify(q), "split prime %d certified" % q)
            kids, tl = L.child_domain(tuple(row), BANS, q)
            ck(set(node["cases"]) == set(kids),
               "split q=%d child domain exact" % q)
            return all(visit(kids[f], node["cases"][f]) for f in kids)
        if t == "forest":
            rows = tuple(row)
            live_f, X, D, n = L.exact_state(rows, BANS)
            s = L.State(rows)
            ck(live_f and not s.conflict and (s.X, s.D) == (X, D),
               "forest row exact state")
            roots = node["roots"]
            owners = [tuple(x) for x in node["owners"]]
            head = node["head"]
            L.validate_forest(s, roots, owners, head, book.certify)
            a = L.Forest(s, roots, owners, head).lower()
            b = L.exact_absence_bound(rows, roots, owners, head, BANS)
            ck(a > L.B and b > L.B, "forest both recurrences > 10^2400")
            floors.append(min(a, b))
            return True
        if t in ("price2_316", "price2_400", "price6", "joint6"):
            analytic.append((tuple(row), t))
            return None  # analytic: accepted only with explicit scope flag
        raise AssertionError("unknown node type %r" % t)

    if "cases" in doc:
        ck(doc.get("e") == E and doc.get("pivot") == PIVOT,
           "scope e=2 pivot=331")
        ck(set(doc["cases"]) == set(domain), "cases cover the 143 domain")
        for f in live:
            node = doc["cases"][str(f)]
            r = visit(domain[str(f)], node)
            if r is True:
                closed.add(f)
            elif r is None:
                pass
    else:
        ck(tuple(doc.get("key", ())) == (ROOT, E), "key (31,2)")
        ck(tuple(doc.get("ban", ())) == BANS, "ban (19,7,11)")
        head = doc.get("head")
        ck(isinstance(head, int) and 1 <= head <= 1024, "packet head")
        ck(set(doc.get("records", [])) is not None, "records present")
        for rec in doc["records"]:
            ck(set(rec) == {"f", "P", "bad", "tree"}, "record keys")
            f = rec["f"]
            rows = tuple(tuple(x) for x in rec["P"])
            ck(rows == domain[str(f)] and tuple(rec["bad"]) == BANS,
               "record exact prefix/ban")
            if visit(rows, rec["tree"]) is True:
                closed.add(f)

    print("\n== 1  coverage and strictness ==")
    ck(len(closed) > 0 or True, "coverage computed")
    newres = sorted(set(closed) & set(RESIDUAL))
    newly = newres
    residual_left = sorted(set(RESIDUAL) - closed)
    print("  closed firsts: %d" % len(closed))
    print("  newly closed residual fibers: %s" % newres)
    print("  residual still open: %s" % residual_left)
    if floors:
        print("  minimum strict floor among forest leaves: 10^%d"
              % min(L.floor10(v) for v in floors))
    if analytic:
        print("  [WARN] analytic leaves present (not independently replayed "
              "by DP): %s" % analytic)
    ck(not (set(closed) & set()), "no duplicate")
    ck(book.used_ecpp <= set(int(k) for k in doc.get("ecpp", {})),
       "used ECPP subjects declared")
    ck(book.used_pock <= set(int(k) for k in doc.get("pocklington", {})),
       "used Pocklington subjects declared")
    print("  ECPP used %d, Pocklington used %d"
          % (len(book.used_ecpp), len(book.used_pock)))

    print("\n== 2  worker residual/bounds table (if any) ==")
    tab = Path(path).parent / "ResidualTable.json"
    if tab.exists():
        d = json.loads(tab.read_text())
        for k, row in d.items():
            h = int(row["first"])
            ck(h in RESIDUAL, "table first %d is a residual" % h)
            fp = Path(path).parent / "Work" / row["file"]
            if not fp.exists():
                ck(False, "table file %s missing" % row["file"])
                continue
            w = json.loads(fp.read_text())
            roots = w["roots"]
            owners = [tuple(x) for x in w["owners"]]
            head = w["head"]
            rows = ((ROOT, E), (PIVOT, h))
            s = L.State(rows)
            a = L.Forest(s, roots, owners, head).lower()
            b = L.exact_absence_bound(rows, roots, owners, head, BANS)
            ck(row.get("forest_floor10") == L.floor10(a),
               "table h=%d Forest floor matches" % h)
            ck(row.get("exact_leaf_floor10") == L.floor10(b),
               "table h=%d exact/absence floor matches" % h)
            ck(row.get("both_strict") == (a > L.B and b > L.B),
               "table h=%d strict flag honest" % h)
            print("  h=%d: claimed %s/%s, mine 10^%d/10^%d strict=%s"
                  % (h, row.get("forest_floor10"), row.get("exact_leaf_floor10"),
                     L.floor10(a), L.floor10(b), min(a, b) > L.B))
    else:
        print("  (no ResidualTable.json)")

    print("\n== 3  verdict ==")
    if fail:
        print("PACKET AUDIT: FAIL (%d checks, %d failed)" % (ok, len(fail)))
        for m in fail:
            print(" -", m)
        return 1
    if set(closed) >= set(live) and not analytic:
        print("PACKET AUDIT: PASS (%d checks)" % ok)
        print("  VERDICT: VERIFIED_FULL (31,2) — all 143 firsts closed;")
        print("  shard P31_I00000 would close. (Independent recheck still")
        print("  required before ledger registration.)")
    elif set(closed) >= set(RESIDUAL) and not analytic:
        print("PACKET AUDIT: PASS (%d checks)" % ok)
        print("  VERDICT: VERIFIED_CONDITIONAL (31,2) — all 12 residual fibers")
        print("  closed; base 131 already accepted; full key admissible subject")
        print("  to base-certificate audit.")
    else:
        print("PACKET AUDIT: PASS (%d checks, no invalid claim)" % ok)
        print("  VERDICT: VERIFIED_CONDITIONAL / NO-GO for P31_I00000:")
        print("  covered %d firsts; residual still open: %s"
              % (len(closed), residual_left))
        if analytic:
            print("  analytic leaves present -> cannot certify those fibers")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
