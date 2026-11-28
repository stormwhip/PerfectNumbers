#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tamper_test.py -- negative control for verify.py.

Copies the certificate, applies one mutation at a time and asserts that the
independent verifier rejects the mutated bundle (non-zero exit status).  This
demonstrates that the verifier is not vacuous: every row, bound, prime and
chain in the certificate is load-bearing.

Run:
    python tamper_test.py
"""

import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERIFY = os.path.join(HERE, "verify.py")
CERT = os.path.join(HERE, "certificate_nine_terminal.json")

PY = sys.executable


def run_verify(path):
    p = subprocess.run(
        [PY, "-I", "-S", "-B", "-X", "int_max_str_digits=0", VERIFY, path],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        encoding="utf-8", errors="replace")
    return p.returncode, p.stdout


def mutations(base):
    out = []

    def add(name, fn):
        c = copy.deepcopy(base)
        fn(c)
        out.append((name, c))

    # 1. replace a forced prime by a composite
    def m1(c):
        c["rows"][0]["t"] = 285
        c["rows"][0]["chain"] = [285, 73, 1801, 7]
    add("row t=283 -> 285 (composite)", m1)

    # 2. flip a congruence sign
    def m2(c):
        assert c["rows"][0]["sign"] == 1
        c["rows"][0]["sign"] = -1
    add("row ell=47 sign + -> -", m2)

    # 3. delete a row (coverage hole)
    def m3(c):
        del c["rows"][4]
    add("drop row ell=83 (coverage)", m3)

    # 4. corrupt a bound
    def m4(c):
        c["derived"]["alpha_allowed"][0] = 92
    add("alpha set 93 -> 92", m4)

    # 5. corrupt a Pocklington witness
    def m5(c):
        c["pocklington"][1]["d"][0][1] += 1
    add("Pocklington b off by one", m5)

    # 6. corrupt a chain arrow
    def m6(c):
        c["rows"][8]["chain"] = [227, 73, 1801, 19]
    add("row ell=113 chain terminal 7 -> 19", m6)

    # 7. corrupt the q-forcing chain
    def m7(c):
        c["q_forcing"]["nodes"][2] = 95
    add("q-forcing node 97 -> 95", m7)

    # 8. corrupt an alpha elimination exponent multiple
    def m8(c):
        c["alpha_eliminations"][2]["exponent_multiple"] = 17
    add("17-exclusion multiple 34 -> 17", m8)

    # 9. corrupt an ell value
    def m9(c):
        c["derived"]["ell_allowed"][0] = 49
    add("ell set 47 -> 49", m9)

    return out


def main():
    with open(CERT, "r", encoding="utf-8") as fh:
        base = json.load(fh)

    rc, out = run_verify(CERT)
    print("baseline verify.py exit =", rc)
    if rc != 0:
        print(out[-3000:])
        return 1

    failed = 0
    for name, cert in mutations(base):
        fd, path = tempfile.mkstemp(suffix=".json", dir=HERE)
        os.close(fd)
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(cert, fh)
            rc, out = run_verify(path)
            good = (rc != 0)
            print("  [%s] tampered: %-45s verify exit=%d"
                  % ("OK" if good else "BAD", name, rc))
            if not good:
                failed += 1
        finally:
            os.unlink(path)

    print()
    if failed:
        print("TAMPER TEST: FAIL (%d mutations were not detected)" % failed)
        return 1
    print("TAMPER TEST: PASS (all 9 mutations detected)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
