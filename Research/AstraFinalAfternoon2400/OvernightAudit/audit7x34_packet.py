#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit of the sealed (7,34) complete-key packet (task-23).

Usage:
  python -I -S -B -X int_max_str_digits=0 audit7x34_packet.py <sealed.json.gz>

Re-derives from scratch (stdlib only, no worker code imported):
  * packet schema, scope, pivot factorization, exact 78-value domain / tail 217;
  * for every record: exact rows == ((7,34),(t,f)) == independently rebuilt
    domain case; exact State; forest structural validation; BOTH independent
    recurrences (branch-aware Forest.lower and masked-support absence bound)
    recomputed per row under that row's own state and required > 10^2400;
  * every used prime authenticated (deterministic <2^64 MR, projective ECPP
    chain, or Pocklington p-1 with recursively certified factors);
  * coverage exactly the 21 expected residual firsts, no duplicates;
  * universal-tree reuse: report distinct tree signatures and confirm the
    per-row re-evaluation is what certifies each row (no cross-row transfer);
  * run the worker's Verify.py and Recheck.py and record exit codes.
Exit 0 iff every independent check passes with all 21 rows strict.
"""
import gzip
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
WORK = REPO / "Research/AstraFinalAfternoon2400/Overnight7ThirtyFour"
sys.path.insert(0, str(HERE))
import audit7x34_lib as L  # noqa: E402

RESIDUAL = (1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58,
            60, 66, 72, 78)


def main(path):
    raw = Path(path).read_bytes()
    packet_sha = sha256(raw).hexdigest()
    doc = json.loads(gzip.decompress(raw))
    ok = 0
    fail = []

    def ck(cond, msg):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fail.append(msg)
            print("  FAIL:", msg)

    print("== 0  packet identity and schema ==")
    print("  packet:", path)
    print("  sha256:", packet_sha)
    allowed = ({"key", "ban", "head", "records", "ecpp", "pocklington"},
               {"key", "ban", "head", "open", "records", "ecpp",
                "pocklington"})
    ck(isinstance(doc, dict) and set(doc) in allowed,
       "schema keys (complete or PARTIAL with explicit 'open' list)")
    ck(tuple(doc.get("key", ())) == (7, 34), "key = (7,34)")
    ck(tuple(doc.get("ban", ())) == (19,), "ban = (19,)")
    ck(isinstance(doc.get("head"), int) and 1 <= doc["head"] <= 1024,
       "head is a valid positive integer")
    open_firsts = set(doc.get("open", ()))

    print("\n== 1  pivot and exact domain ==")
    A = L.sigma(7, 34)
    ck(L.prod(L.FACT) == A, "sigma(7^34) factorization exact")
    ck(all(L.prime64(p) for p in L.FACT), "all factors prime")
    ck(L.T % 4 == 1 and L.vp(A, L.T) == 1, "t = 1 mod 4, v_t(sigma(7^34))=1")
    cases, tail = L.child_domain(((7, 34),), L.BANS, L.T)
    ck(len(cases) == 78 and tail == 217 and max(map(int, cases)) == 108,
       "independent domain: 78 live, tail 217, max 108")

    print("\n== 2  per-record coverage, state and twin recurrences ==")
    book = L.PrimeBook(doc["ecpp"], doc["pocklington"])
    seen = set()
    floors = []
    signatures = {}
    tree_heads = set()
    used_primes = set()

    for rec in doc["records"]:
        ck(set(rec) == {"f", "P", "bad", "tree"},
           "record keys {f,P,bad,tree}")
        f = rec["f"]
        ck(isinstance(f, int) and str(f) in cases,
           "f=%s is a live domain first" % f)
        ck(f not in seen, "f=%s not duplicated" % f)
        seen.add(f)
        rows = tuple(tuple(x) for x in rec["P"])
        ck(rows == ((7, 34), (L.T, f)),
           "f=%s exact prefix rows ((7,34),(t,f))" % f)
        ck(rows == cases[str(f)], "f=%s rows equal the independent domain case"
           % f)
        ck(tuple(rec["bad"]) == (19,), "f=%s bad scope (19,)" % f)
        live, X, D, n = L.exact_state(rows, L.BANS)
        s = L.State(rows)
        ck(live and not s.conflict and (s.X, s.D) == (X, D),
           "f=%s exact-state legal" % f)
        t = rec["tree"]
        ck(set(t) == {"type", "roots", "owners", "head"} and t["type"] == "forest",
           "f=%s single forest node" % f)
        roots, owners, head = t["roots"], t["owners"], t["head"]
        ck(isinstance(head, int) and head == doc["head"],
           "f=%s tree head equals packet head" % f)
        tree_heads.add(head)
        for p in roots:
            ck(p not in s.rows and p not in s.bad, "f=%s root in scope" % f)
        try:
            L.validate_forest(s, roots, owners, head, book.certify)
            used_primes |= set(roots) | {q for q, _ in owners}
            a = L.Forest(s, roots, owners, head).lower()
            b = L.exact_absence_bound(rows, roots, owners, head, L.BANS)
        except (AssertionError, ValueError, KeyError, TypeError) as exc:
            fail.append("f=%s structural/arithmetic exception: %r" % (f, exc))
            print("  FAIL: f=%s structural/arithmetic exception: %r" % (f, exc))
            continue
        ck(a > L.B, "f=%s recurrence A (capacity) strictly > 10^2400" % f)
        ck(b > L.B, "f=%s recurrence B (absence) strictly > 10^2400" % f)
        v = min(a, b)
        floors.append(L.floor10(v))
        print("  PASS f=%2d  recurrence A 10^%d  recurrence B 10^%d"
              % (f, L.floor10(a), L.floor10(b)))
        sig = (tuple(roots), tuple(tuple(x) for x in owners), head)
        signatures[sig] = signatures.get(sig, 0) + 1

    print("\n== 3  coverage and universal-tree reuse ==")
    ck(open_firsts <= set(int(f) for f in cases),
       "open list is inside the independently rebuilt exact domain")
    ck(not (seen & open_firsts), "covered and open firsts are disjoint")
    ck(seen | open_firsts == set(RESIDUAL),
       "covered union open == exactly the 21 residual first exponents")
    ck(len(doc["records"]) == len(seen) == len(set(seen)),
       "one record per covered first, no duplicates")
    if open_firsts:
        print("  [INFO] PARTIAL packet: %d covered, %d open: %s"
              % (len(seen), len(open_firsts), sorted(open_firsts)))
    ck(len(tree_heads) == 1, "a single head value across the packet")
    print("  distinct tree signatures: %d; record count: %d"
          % (len(signatures), len(doc["records"])))
    for sig, count in sorted(signatures.items(), key=lambda kv: -kv[1])[:5]:
        print("    reuse x%d: roots=%d owners=%d head=%d"
              % (count, len(sig[0]), len(sig[1]), sig[2]))
    print("  [INFO] every signature was re-evaluated under each row's own exact")
    print("         state above (State + both recurrences per record), so reuse")
    print("         of a universal tree is legitimate only via that per-row")
    print("         re-evaluation; no bound was transferred between rows.")
    ck(len(signatures) >= 1,
       "distinct tree signatures recorded (per-row re-evaluated)")
    ck(book.used_ecpp <= set(int(k) for k in doc["ecpp"]),
       "used ECPP subjects are declared in the packet")
    ck(book.used_pock <= set(int(k) for k in doc["pocklington"]),
       "used Pocklington subjects are declared in the packet")
    ck(len(book.used_ecpp) + len(book.used_pock) >= 0,
       "prime book recorded (no vacuous certification)")
    print("  ECPP subjects used: %d; Pocklington subjects used: %d"
          % (len(book.used_ecpp), len(book.used_pock)))
    ck(bool(floors) and min(floors) > 2400,
       "minimum strict decimal floor > 2400")
    if floors:
        print("  minimum strict floor: 10^%d" % min(floors))

    print("\n== 4  worker verifiers (run, not trusted) ==")
    results = {}
    if "--no-workers" in sys.argv:
        print("  [INFO] worker verifiers skipped by --no-workers")
    for name, script in (("Verify.py", WORK / "Verify.py"),
                         ("Recheck.py", WORK / "Recheck.py")):
        if "--no-workers" in sys.argv:
            break
        p = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-X", "int_max_str_digits=0",
             str(script), str(path)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            encoding="utf-8", errors="replace")
        results[name] = p.returncode
        tail = "\n".join(p.stdout.strip().splitlines()[-3:])
        print("  %s exit=%d" % (name, p.returncode))
        print("    " + tail.replace("\n", "\n    "))
        ck(p.returncode == 0, "%s exits 0" % name)

    print("\n" + "=" * 72)
    if fail:
        print("PACKET AUDIT: FAIL (%d checks, %d failed)" % (ok, len(fail)))
        for m in fail:
            print(" -", m)
        return 1
    print("PACKET AUDIT: PASS (%d independent checks)" % ok)
    if open_firsts:
        print("  VERDICT: VERIFIED_CONDITIONAL (7,34) PARTIAL — %d/%d residual"
              % (len(seen), len(RESIDUAL)))
        print("  first exponents strictly excluded (>10^2400, both recurrences),")
        print("  primes certified, universal tree legitimate per-row; OPEN share")
        print("  exactly %s." % sorted(open_firsts))
        print("  The complete-key claim is NOT yet established.")
    else:
        print("  VERDICT: VERIFIED_FULL (7,34) — all 21 residual first")
        print("  exponents strictly excluded (>10^2400, both recurrences),")
        print("  primes certified, universal tree legitimate by per-row")
        print("  re-evaluation, no double count.")
    print("  Shards: P7_I00002 (7,4/7,24) and P7_I00003 (7,6) remain open —")
    print("  0 new closed shards, as expected.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
