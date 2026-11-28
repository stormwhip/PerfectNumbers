#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent audit of the (11,18) NEGATIVE/obstruction report, plus the
working-tree evidence that appeared in parallel (local factor bank shard +
Overnight11-18b packet).

auditor-one (task-22).  No worker discovery code is imported; the two frozen
recurrences used for the bounds are my own transcriptions from the frozen
Compose/PivotCheck conventions (same code as my earlier audits).

Checks:
  * t = sigma(11^18) prime, exact first-pivot domain 37 / tail 127, accepted
    15 + nested 9, residual 21;
  * for every residual: floor10(X*D) mandatory digits, X*D < 10^1986 < 10^2400,
    the empty-forest identity bound == X*D, trial-division small roots and the
    improved roots-only bound, all matching the report table;
  * the 15 frozen first forests + nested f=9 replayed with both recurrences
    (>10^2400), and the "not generically resistant" claim (accepted gain 1879 /
    floor 3395);
  * committed-evidence inventory: only the 15 first forests and f=9 are
    committed, no residue packet;
  * the parallel working-tree evidence: the local bank fully factors D for six
    residuals (verified by product over the recorded roots), Overnight11-18b's
    six full-fiber forests still give <10^2400 (my own DP), and its nested split
    attempts leave at least one open child in every split (no fiber closed);
  * reconciliation of those facts with the report's "missing committed
    evidence" wording.

Run:
  python -I -S -B -X int_max_str_digits=0 audit_neg_1118.py
Exit 0 iff all checks pass.
"""

import gzip
import json
import subprocess
import sys
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASTRA = HERE.parent
REPO = HERE.parents[2]
DIR = ASTRA / "Overnight11-18"
DIRB = ASTRA / "Overnight11-18b"
EL = ASTRA / "ElevenThirteen"
ECPP = REPO / "Research" / "NightOrder" / "ECPP"
B = 10 ** 2400
P, E = 11, 18
T = 6115909044841454629
HEAD = 75
ACCEPTED = [14, 21, 29, 32, 38, 44, 45, 49, 50, 53, 54, 57, 58, 60, 61]
RESIDUAL = [1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28, 30, 33, 36,
            40, 42, 46, 52]
MANDATORY = {1: 56, 2: 93, 4: 169, 5: 206, 8: 319, 10: 393, 12: 469, 16: 619,
             17: 657, 22: 845, 24: 920, 25: 957, 26: 995, 28: 1070, 30: 1145,
             33: 1258, 36: 1371, 40: 1521, 42: 1596, 46: 1747, 52: 1972}
IMPROVED = {1: 61, 2: 112, 4: 190, 5: 261, 8: 346, 10: 402, 12: 485, 16: 619,
            17: 735, 22: 853, 24: 957, 25: 988, 26: 1050, 28: 1085, 30: 1145,
            33: 1291, 36: 1417, 40: 1521, 42: 1599, 46: 1757, 52: 1986}

Bm = __import__("runpy").run_path(str(HERE / "audit_11x16_b.py"))
B19 = __import__("runpy").run_path(str(HERE / "audit_19x222.py"))
is_prime64 = Bm["is_prime64"]
certify_ecpp = Bm["certify_ecpp"]
St = Bm["St"]
Forest = Bm["Forest"]
exact_leaf = Bm["exact_leaf"]
validate_forest = Bm["validate_forest"]
floor10 = Bm["floor10"]
geometric = Bm["geometric"]
vp = Bm["vp"]
split_domain = B19["split_domain"]


class Audit:
    def __init__(self):
        self.passed = 0
        self.failed = []

    def sec(self, t):
        print("\n== %s ==" % t)

    def check(self, cond, msg, detail=""):
        if cond:
            self.passed += 1
            print("  [PASS] %s" % msg)
        else:
            self.failed.append((msg, detail))
            print("  [FAIL] %s   %s" % (msg, detail))


A = Audit()


def sieve(limit):
    bs = bytearray(b"\x01") * (limit + 1)
    bs[0] = bs[1] = 0
    i = 2
    while i * i <= limit:
        if bs[i]:
            bs[i * i::i] = b"\x00" * (((limit - i * i) // i) + 1)
        i += 1
    return [i for i in range(limit + 1) if bs[i]]


PRIMES1E6 = None


class PrimeBook:
    def __init__(self, book=None):
        self.book = book or {}
        self.used = set()

    def prime(self, q):
        if q < 2 ** 64:
            return is_prime64(q)
        key = str(q)
        if key in self.book:
            self.used.add(key)
            return certify_ecpp(q, self.book[key])
        p = ECPP / (sha256(key.encode()).hexdigest()[:24] + ".json.gz")
        if p.is_file():
            rows = json.loads(gzip.decompress(p.read_bytes()))
            self.used.add(key)
            return certify_ecpp(q, rows)
        return False


def state_D(rows):
    """X, D (my St convention) and mandatory divisor X*D."""
    s = St(rows)
    return s.X, s.D


def main():
    global PRIMES1E6
    cert = json.loads((DIR / "Certificate.json").read_bytes())
    rep = " ".join((DIR / "Report.md").read_text(encoding="utf8").split())

    # ---------------------------------------------------------------- 1
    A.sec("1  (11,18): pivot and exact first-pivot domain")
    A.check((P ** (E + 1) - 1) // (P - 1) == T,
            "t = sigma(11^18) = 6115909044841454629")
    A.check(is_prime64(T), "t prime (deterministic 64-bit MR)")
    A.check(T % 4 == 1, "t = 1 mod 4")
    live, tail = split_domain(((P, E),), T, (19, 7))
    A.check(len(live) == 37, "37 live first exponents (got %d)" % len(live))
    A.check(tail == 127, "strict raw tail 127 (got %d)" % tail)
    A.check(sorted(live) == cert["domain"]["live_firsts"],
            "domain equals certificate live list")
    A.check(sorted(ACCEPTED) == cert["domain"]["accepted_first_forests"],
            "15 accepted first forests match the certificate")
    residual = [f for f in live if f not in ACCEPTED and f != 9]
    A.check(residual == RESIDUAL == cert["domain"]["residual_firsts"],
            "residual = 37-15-1 = 21 = certificate list")
    A.check(9 in live and 9 not in residual,
            "nested first f=9 is live and removed from the residual")
    fc = json.loads((EL / "ForestCoverage.json").read_bytes())["11:18"]
    A.check(sorted(set(fc["remaining"]) - {9}) == RESIDUAL,
            "frozen ForestCoverage remaining (22) minus nested f=9 gives 21")

    # ---------------------------------------------------------------- 2
    A.sec("2  (11,18): residual mandatory bounds, empty forests and small roots")
    PRIMES1E6 = sieve(10 ** 6)
    max_floor = 0
    for f in RESIDUAL:
        rows = ((P, E), (T, f))
        X, D = state_D(rows)
        mandatory = X * D
        A.check(floor10(mandatory) == MANDATORY[f],
                "f=%d: X*D floor10 %d matches the report" % (f, MANDATORY[f]))
        A.check(mandatory < 10 ** 1986 < B,
                "f=%d: X*D < 10^1986 < 10^2400" % f)
        max_floor = max(max_floor, floor10(mandatory))
        # empty forest identity: both frozen recurrences return exactly X*D
        s = St(rows)
        e1 = Forest(s, [], [], HEAD).lower()
        e2 = exact_leaf(rows, [], [], HEAD)
        A.check(e1 == e2 == mandatory,
                "f=%d: empty-forest bound is exactly X*D for both recurrences" % f)
        # small-prime roots from trial division <= 1e6
        roots = [p for p in PRIMES1E6 if D % p == 0]
        A.check(all(D % p == 0 and is_prime64(p) for p in roots),
                "f=%d: %d small prime roots of D (trial division <=10^6)"
                % (f, len(roots)))
        cb = {tuple(r) for r in cert["residual_bounds"] if r["f"] == f}
        A.check(bool(cb), "f=%d: residual record present" % f)
        rec = [r for r in cert["residual_bounds"] if r["f"] == f][0]
        A.check([[p, vp(D, p)] for p in roots] ==
                [list(t) for t in rec["small_roots"]],
                "f=%d: my small roots equal the certificate's" % f)
        A.check(rec["mandatory_digits"] == MANDATORY[f] and
                rec["required_gain"] == 2400 - MANDATORY[f] and
                rec["closed"] is False,
                "f=%d: certificate mandatory digits/gain/closed=false" % f)
        if roots:
            validate_forest(s, roots, [], HEAD, lambda q: is_prime64(q))
            b1 = Forest(s, roots, [], HEAD).lower()
            b2 = exact_leaf(rows, roots, [], HEAD)
            A.check(b1 > mandatory and b2 > mandatory,
                    "f=%d: roots-only forest strictly improves on X*D" % f)
            A.check(floor10(min(b1, b2)) == IMPROVED[f],
                    "f=%d: improved bound floor %d matches the report"
                    % (f, IMPROVED[f]))
        else:
            A.check(IMPROVED[f] == MANDATORY[f],
                    "f=%d: no small root -> improved bound equals X*D" % f)
        A.check(IMPROVED[f] < 2400, "f=%d: improved bound still < 10^2400" % f)
    A.check(max_floor == 1972, "largest X*D floor10 over residuals = 1972 (f=52)")

    # ---------------------------------------------------------------- 3
    A.sec("3  (11,18): 15 frozen forests + nested f=9 replayed")
    fdata = json.loads(gzip.decompress((EL / "Forests.json.gz").read_bytes()))
    rows11 = fdata["rows"]["11:18"]
    A.check(sorted(int(k) for k in rows11) == sorted(ACCEPTED),
            "Forests.json.gz has exactly the 15 accepted 11:18 fibers")
    book = PrimeBook(fdata["ecpp"])
    acc = {}
    for f in ACCEPTED:
        leaf = rows11[str(f)]
        roots = [int(z) for z in leaf["roots"]]
        owners = [(int(a), int(b)) for a, b in leaf["owners"]]
        head = int(leaf["head"])
        s = St(((P, E), (T, f)))
        validate_forest(s, roots, owners, head, book.prime)
        b1 = Forest(s, roots, owners, head).lower()
        b2 = exact_leaf(((P, E), (T, f)), roots, owners, head)
        A.check(b1 > B and b2 > B, "f=%d: accepted forest > 10^2400 (floors %d/%d)"
                % (f, floor10(b1), floor10(b2)))
        mand = floor10(s.base)
        acc[f] = (mand, floor10(min(b1, b2)), floor10(min(b1, b2)) - mand)
    maxgain = max(acc.values(), key=lambda v: v[2])
    A.check(maxgain[2] == 1879 and max(v[1] for v in acc.values()) == 3395,
            "accepted forests: max gain 1879 (f=14) and max floor 3395")
    A.check(acc[14][0] == 544 and acc[14][1] == 2423,
            "f=14: mandatory 10^544 -> floor 10^2423 (gain 1879)")
    for r in cert["accepted_forest_gains"]:
        A.check(acc[r["f"]] == (r["mandatory_digits"], r["achieved"], r["gain"]),
                "certificate accepted gain for f=%d matches recomputation" % r["f"])
    need = {f: 2400 - MANDATORY[f] for f in RESIDUAL}
    below = sorted(f for f, g in need.items() if g < 1879)
    A.check(below == [16, 17, 22, 24, 25, 26, 28, 30, 33, 36, 40, 42, 46, 52],
            "14 of 21 residuals need less gain than the accepted f=14 forest")
    # nested f=9 packet
    pkt = json.loads(gzip.decompress((EL / "Second-11-18-9.json.gz").read_bytes()))
    A.check((pkt["row"]["p"], pkt["row"]["e"], pkt["row"]["f"]) == (P, E, 9),
            "nested packet row is (11,18,9)")
    pbook = PrimeBook(pkt["ecpp"])
    nleaves = 0
    nsplit = 0

    def walk(prefix, node):
        nonlocal nleaves, nsplit
        if "split" in node:
            z = int(node["split"])
            A.check(pbook.prime(z), "nested f=9: split prime authenticated")
            children, _tail = split_domain(tuple(prefix), z, (19, 7))
            A.check(set(node["cases"]) == {str(k) for k in children},
                    "nested f=9: exact child set (%d children)" % len(children))
            nsplit += 1
            for h, new in children.items():
                walk(new, node["cases"][str(h)])
        else:
            roots = [int(z) for z in node["roots"]]
            owners = [(int(a), int(b)) for a, b in node["owners"]]
            head = int(node["head"])
            s = St(prefix)
            validate_forest(s, roots, owners, head, pbook.prime)
            b1 = Forest(s, roots, owners, head).lower()
            b2 = exact_leaf(prefix, roots, owners, head)
            A.check(b1 > B and b2 > B,
                    "nested f=9: forest leaf > 10^2400 (floor %d)" % floor10(min(b1, b2)))
            nleaves += 1

    walk(((P, E), (T, 9)), pkt["row"]["tree"])
    A.check(nsplit == 1 and nleaves == 11,
            "nested f=9: 1 split, 11 strict forest leaves (REPORT)")
    A.check(pbook.used == set(pkt["ecpp"]),
            "nested f=9: every packet ECPP chain consumed")

    # ---------------------------------------------------------------- 4
    A.sec("4  (11,18): committed-evidence inventory")
    seconds = sorted(p.name for p in EL.glob("Second-11-18-*"))
    A.check(seconds == ["Second-11-18-9.json.gz"],
            "only the f=9 nested packet exists for (11,18); no residual packet")
    A.check(sorted(int(k) for k in rows11) == sorted(ACCEPTED),
            "forest packet contains only the 15 accepted fibers")
    r = subprocess.run(["git", "ls-files", "Research/AstraFinalAfternoon2400/ElevenThirteen"],
                       cwd=REPO, capture_output=True, text=True)
    tracked = [x for x in r.stdout.splitlines() if "11-18" in x]
    A.check(tracked == ["Research/AstraFinalAfternoon2400/ElevenThirteen/Second-11-18-9.json.gz"],
            "git-tracked (11,18) packets = only Second-11-18-9.json.gz")
    for claim in ("No such factorization is contained in the committed evidence",
                  "New packets cannot be built and verified from committed "
                  "evidence alone",
                  "This is **not** a \"no forest DP can exceed `B`\" obstruction"):
        A.check(claim in rep or claim.replace("*", "") in rep.replace("*", ""),
                "REPORT states: %r" % claim[:60])
    A.check("PARTIAL / blocked by missing discovery-and-factorization evidence" in rep,
            "REPORT status: blocked by missing discovery/factorization evidence")
    A.check("the blocker is the missing factorization /\n discovery data" in
            (DIR / "Report.md").read_text(encoding="utf8") or
            "the blocker is the missing factorization" in rep,
            "REPORT names the blocker as missing factorization/discovery data")

    # ---------------------------------------------------------------- 5
    A.sec("5  (11,18): reconciliation with the parallel working-tree evidence")
    bank = ASTRA / "OvernightEvidenceAudit" / "bank"
    A.check(bank.is_dir(), "local factor bank OvernightEvidenceAudit/bank exists")
    ftab = (bank / "factor_table.md").read_text(encoding="utf8")
    six = [1, 2, 4, 10, 22, 28]
    for f in six:
        A.check(("| 11,18 | %d |" % f) in ftab and "**yes**" in
                "|".join(line for line in ftab.splitlines()
                         if line.startswith("| 11,18 | %d |" % f)),
                "bank factor table: (11,18) f=%d D fully factored" % f)
    bounds = json.loads((DIRB / "bounds_iter.json").read_bytes())
    A.check(sorted(int(k) for k in bounds) == six,
            "Overnight11-18b covers the six bank-factored residuals")
    pbook2 = PrimeBook()
    floors = {1: 515, 2: 1154, 4: 1298, 10: 1942, 22: 1772, 28: 1992}
    for F in six:
        data = bounds[str(F)]
        rows = ((P, E), (T, F))
        s = St(rows)
        roots = [int(z) for z in data["roots"]]
        owners = [(int(a), int(b)) for a, b in data["owners"]]
        head = int(data["head"])
        # the recorded roots must factor D exactly (bank full factorization)
        prod = 1
        for z in roots:
            prod *= z ** vp(s.D, z)
        A.check(prod == s.D,
                "F=%d: product of recorded roots^multiplicity equals D exactly" % F)
        A.check(all(pbook2.prime(z) for z in roots),
                "F=%d: every recorded root is prime (MR/ECPP)" % F)
        validate_forest(s, roots, owners, head, pbook2.prime)
        b1 = Forest(s, roots, owners, head).lower()
        b2 = exact_leaf(rows, roots, owners, head)
        A.check(b1 < B and b2 < B,
                "F=%d: full-D forest floor %d/%d strictly < 10^2400 "
                "(no closure)" % (F, floor10(b1), floor10(b2)))
        A.check(floor10(min(b1, b2)) == floors[F],
                "F=%d: my floor %d matches Overnight11-18b's %d"
                % (F, floor10(min(b1, b2)), floors[F]))
    ver = json.loads((DIRB / "verification.json").read_bytes())
    A.check(ver["all_closed"] is False and ver["closures"] == [],
            "Overnight11-18b verification: all_closed=false, closures=[]")
    # nested split attempts: every split leaves at least one open child
    splits = json.loads((DIRB / "split_candidates.json").read_bytes())
    open_f = {"22": [], "28": [], "10": []}
    for F in ("22", "28", "10"):
        entry = splits[F]
        A.check(entry["closed"] is False,
                "F=%s: Overnight11-18b records the fiber as NOT closed" % F)
        for sp in entry["splits"]:
            z = int(sp["z"])
            A.check(pbook2.prime(z), "F=%s split root authenticated" % F)
            children = sp["children"]
            opens = []
            for hs, node in children.items():
                if isinstance(node, str):      # "trivial-base": excluded by size
                    continue
                f = int(hs)
                rows = ((P, E), (T, int(F)), (z, f))
                s = St(rows)
                roots = [int(q) for q in node["roots"]]
                owners = [(int(a), int(b)) for a, b in node["owners"]]
                head = int(node["head"])
                validate_forest(s, roots, owners, head, pbook2.prime)
                b1 = Forest(s, roots, owners, head).lower()
                b2 = exact_leaf(rows, roots, owners, head)
                fl = floor10(min(b1, b2))
                if fl < 2400:
                    opens.append(f)
            A.check(bool(opens),
                    "F=%s split at z(%d digits): at least one open child %r"
                    % (F, len(sp["z"]), opens))
            A.check(sp["closed"] is False,
                    "F=%s split at z(%d digits) recorded not closed" % (F, len(sp["z"])))
            open_f[F].extend(opens)
    A.check(sorted(set(open_f["10"])) == [1, 2, 4, 6, 10],
            "F=10 open children are exactly {1,2,4,6,10} (REPORT)")
    A.check(sorted(set(open_f["22"])) == [1, 2],
            "F=22 open children are {1,2} (REPORT)")
    A.check(sorted(set(open_f["28"])) == [1],
            "F=28 open child is {1} (REPORT)")
    # untracked status of the parallel evidence
    r = subprocess.run(["git", "ls-files",
                        "Research/AstraFinalAfternoon2400/Overnight11-18b",
                        "Research/AstraFinalAfternoon2400/OvernightEvidenceAudit"],
                       cwd=REPO, capture_output=True, text=True)
    A.check(r.stdout.strip() == "",
            "parallel bank + Overnight11-18b are UNTRACKED (not committed evidence)")
    rv = subprocess.run([sys.executable, "-I", "-S", "-B",
                         "-X", "int_max_str_digits=0",
                         str(DIRB / "Verify21.py")],
                        cwd=str(DIRB), capture_output=True, text=True)
    A.check(rv.returncode == 0,
            "Overnight11-18b Verify21.py exits 0 (cross-check)")
    print("  [INFO] PROMINENT: the working tree now contains a local factor bank "
          "that fully factors D for (11,18) residuals f=1,2,4,10,22,28, and a "
          "parallel packet (Overnight11-18b) whose full-fiber forests reach floors "
          "515/1154/1298/1942/1772/1992 - all < 10^2400, and whose split attempts "
          "all leave an open child. So (11,18) is still OPEN, not reopened; but the "
          "report's 'missing factorization evidence' must be read as 'missing "
          "COMMITTED evidence': untracked evidence now exists and is still short.")

    print("\n" + "=" * 72)
    if A.failed:
        print("AUDIT 11x18: FAIL (%d passed, %d failed)" % (A.passed, len(A.failed)))
        for msg, det in A.failed:
            print("  FAIL: %s   %s" % (msg, det))
        return 1
    print("AUDIT 11x18: ALL %d INDEPENDENT CHECKS PASSED" % A.passed)
    return 0


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    sys.exit(main())
