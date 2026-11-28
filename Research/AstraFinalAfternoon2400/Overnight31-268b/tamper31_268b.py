#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Negative control for verify31_268b.py: mutated certificates must be rejected."""
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE / "verify31_268b.py"
CERT = HERE / "certificate_31_268b.json"
PY = sys.executable


def run(path):
    p = subprocess.run([PY, "-I", "-S", "-B", "-X", "int_max_str_digits=0",
                        str(VERIFY), "--quiet", str(path)],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, p.stdout


def mutations(base):
    out = []

    def add(name, fn):
        c = copy.deepcopy(base)
        fn(c)
        out.append((name, c))

    def set_counts(c):
        c["candidate_set"]["counts"]["S"] = 318
    add("candidate count S 319 -> 318", set_counts)

    def cap_shift(c):
        k = sorted(c["caps"], key=int)[0]
        c["caps"][k] += 2
    add("one paid-cost cap shifted by 2", cap_shift)

    def dead_clear(c):
        c["base3"]["H4"]["dead"] = []
    add("H>=4 base-3 dead list erased", dead_clear)

    def totals_shift(c):
        c["totals"]["non3_survivor_pairs"] += 1
    add("non-3 survivor count off by one", totals_shift)

    def extras_drop(c):
        k = sorted(c["candidate_set"]["extras"], key=int)[0]
        del c["candidate_set"]["extras"][k]
    add("one extra candidate removed", extras_drop)

    def prefix_shift(c):
        c["prefix"]["A_digits"] = 396
    add("A digit count 397 -> 396", prefix_shift)

    return out


def main():
    base = json.loads(CERT.read_bytes())
    rc, out = run(CERT)
    print("baseline verify31_268b.py exit =", rc)
    if rc != 0:
        print(out[-3000:])
        return 1
    bad = 0
    muts = mutations(base)
    for name, cert in muts:
        fd, path = tempfile.mkstemp(suffix=".json", dir=str(HERE))
        os.close(fd)
        try:
            Path(path).write_text(json.dumps(cert), encoding="utf8")
            rc, out = run(path)
            ok = rc != 0
            print("  [%s] tampered: %-40s verify exit=%d"
                  % ("OK" if ok else "BAD", name, rc))
            if not ok:
                bad += 1
        finally:
            os.unlink(path)
    print()
    if bad:
        print("TAMPER TEST: FAIL (%d mutations not detected)" % bad)
        return 1
    print("TAMPER TEST: PASS (all %d mutations detected)" % len(muts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
