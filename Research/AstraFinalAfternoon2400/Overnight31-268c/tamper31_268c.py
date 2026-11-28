#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Negative control for verify31_268c.py: mutated certificates must be rejected."""
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE / "verify31_268c.py"
CERT = HERE / "certificate_31_268c.json"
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

    add("subcase A removes one fewer pair",
        lambda c: c["conditional_subcases"]["A"]["removed"].pop())
    add("subcase B boundary changed",
        lambda c: c["conditional_subcases"]["B"]["caps"].__setitem__(
            sorted(c["conditional_subcases"]["B"]["caps"], key=int)[0],
            c["conditional_subcases"]["B"]["caps"][
                sorted(c["conditional_subcases"]["B"]["caps"], key=int)[0]] + 2))
    add("totals: unconditional pairs changed",
        lambda c: c["totals"].__setitem__(
            "unconditional_H4_survivor_pairs",
            c["totals"]["unconditional_H4_survivor_pairs"] + 1))
    add("obstruction record falsified",
        lambda c: c["obstruction"].__setitem__("subsumption_checked_pairs", 1))
    add("H=3 survivor count changed",
        lambda c: c["totals"].__setitem__("H3_survivor_h_values", 204))
    add("frozen reference hash corrupted",
        lambda c: c["frozen_reference"].__setitem__(
            "Overnight31-268b/certificate_31_268b.json", "0" * 64))
    return out


def main():
    base = json.loads(CERT.read_bytes())
    rc, out = run(CERT)
    print("baseline verify31_268c.py exit =", rc)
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
            print("  [%s] tampered: %-44s verify exit=%d"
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
