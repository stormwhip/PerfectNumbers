#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Negative control for verify11x16.py: mutated certificates must be rejected."""
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE / "verify11x16.py"
CERT = HERE / "certificate_11x16.json"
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

    add("residual_18 first value 1 -> 3",
        lambda c: c["residual_18"].__setitem__(0, 3))
    add("price_closed set back to [52]",
        lambda c: c.__setitem__("price_closed", [52]))
    add("alpha=1 closed set extended to i=12",
        lambda c: c["price_ibranch"]["52"]["alpha1_closed_i"].append(12))
    add("alpha=1 open range truncated",
        lambda c: c["price_ibranch"]["60"]["alpha1_open_i"].pop())
    add("alpha>=5 closed list truncated",
        lambda c: c["price_ibranch"]["52"]["alpha_ge5_closed_i"].pop())
    add("accepted_25 drops 9",
        lambda c: c["accepted_25"].remove(9))
    add("frozen forest hash corrupted",
        lambda c: c["frozen_inputs"].__setitem__(
            "ElevenThirteen/Forests.json.gz", "0" * 64))
    add("T-1 factor changed",
        lambda c: c["t_pratt"]["T_minus_1_factors"][0].__setitem__(0, 4))
    add("price F numerator off by one",
        lambda c: c["price_ibranch"]["52"]["F"].__setitem__(
            0, str(int(c["price_ibranch"]["52"]["F"][0]) + 1)))
    add("retraction status cleared",
        lambda c: c["price_retraction"].__setitem__("status", "CLOSED"))
    add("obstruction D_digits changed",
        lambda c: c["obstruction"]["2"].__setitem__("D_digits", 35))
    return out


def main():
    base = json.loads(CERT.read_bytes())
    rc, out = run(CERT)
    print("baseline verify11x16.py exit =", rc)
    if rc != 0:
        print(out[-3000:])
        return 1
    bad = 0
    for name, cert in mutations(base):
        fd, path = tempfile.mkstemp(suffix=".json", dir=str(HERE))
        os.close(fd)
        try:
            Path(path).write_text(json.dumps(cert), encoding="utf8")
            rc, out = run(path)
            ok = rc != 0
            print("  [%s] tampered: %-42s verify exit=%d"
                  % ("OK" if ok else "BAD", name, rc))
            if not ok:
                bad += 1
        finally:
            os.unlink(path)
    print()
    if bad:
        print("TAMPER TEST: FAIL (%d mutations not detected)" % bad)
        return 1
    print("TAMPER TEST: PASS (all %d mutations detected)" % len(mutations(base)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
