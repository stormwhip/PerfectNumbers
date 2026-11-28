#!/usr/bin/env python3
"""Adversarial (mutation) test of the acceptance verifier.

Every mutation of a certificate must be REJECTED (verifier exits non-zero), and the honest
certificates must be accepted.  This demonstrates the verifier is not trusting certificate
fields: it re-derives the index lists and re-checks every arithmetic / primality assertion.

Run:  python tamper_test.py [certificate.json]
Default certificate: certificate_m1_m5_m17.json (v2).  The old v1 certificate is also tested
for backwards compatibility when present.
Creates no files outside the system temp directory.
"""
import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VERIFIER = os.path.join(HERE, "verify_certificate.py")
DEFAULT_CERT = os.path.join(HERE, "certificate_m1_m5_m17.json")
BASE = [sys.executable, "-I", "-S", "-B", "-X", "int_max_str_digits=0", VERIFIER]


def run(cert_obj):
    fd, path = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(cert_obj, fh)
        p = subprocess.run(BASE + [path], capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr
    finally:
        os.unlink(path)


def main(argv):
    cert_path = argv[1] if len(argv) > 1 else DEFAULT_CERT
    with open(cert_path) as fh:
        good = json.load(fh)
    rc, out, err = run(good)
    assert rc == 0, ("honest certificate rejected", rc, out, err)
    print("baseline: verifier accepts the honest certificate (exit 0)")

    blocks = good["blocks"]
    surv = good["survivors"]
    assert surv, "this certificate has no survivors; use the v1 test for certificate.json"
    sv = surv[0]
    m_sv, s_sv = sv["m"], sv["s"]

    def mut_family_prime(c):
        blk = c["blocks"]["5"]
        blk["families"][0]["p"] = 6

    def mut_family_members(c):
        blk = c["blocks"]["5"]
        fam = blk["families"][1]
        fam["members"] = fam["members"] + [fam["members"][0] + 1]

    def mut_family_covered(c):
        c["blocks"]["5"]["family_covered"] = c["blocks"]["5"]["family_covered"] + [680]

    def mut_bad_divisor(c):
        for r in c["blocks"]["17"]["records"]:
            if r["divisor"] is not None:
                r["divisor"] += 2
                return
        raise AssertionError("no explicit divisor to mutate")

    def mut_drop_record(c):
        c["blocks"]["5"]["records"] = c["blocks"]["5"]["records"][1:]

    def mut_duplicate_record(c):
        c["blocks"]["5"]["records"].append(copy.deepcopy(c["blocks"]["5"]["records"][0]))

    def mut_fermat_base(c):
        for r in c["blocks"]["1"]["records"]:
            if r["fermat_base"] is not None:
                r["fermat_base"] = 1
                return
        raise AssertionError("no fermat base to mutate")

    def mut_scope_multiplier(c):
        c["scope"]["multipliers"] = c["scope"]["multipliers"] + [25]

    def mut_counts_total(c):
        c["counts_total"]["family_covered"] += 1

    def mut_missing_survivor(c):
        c["survivors"] = []

    def mut_survivor_d(c):
        c["survivors"][0]["prime_proof"]["d"] = 999

    def mut_survivor_residue(c):
        svv = c["survivors"][0]
        pp = svv["prime_proof"]
        if "per_prime_factor" in pp:
            key = sorted(pp["per_prime_factor"].keys(), key=int)[0]
            pp["per_prime_factor"][key]["u_divisor_residue"] += 1
        else:
            key = sorted(pp["u_divisor_residues"].keys(), key=int)[0]
            pp["u_divisor_residues"][key] += 1

    def mut_survivor_factorization(c):
        svv = c["survivors"][0]
        svv["prime_proof"]["n_plus_1_factorization"] = \
            svv["prime_proof"]["n_plus_1_factorization"][:1]

    def mut_survivor_external(c):
        c["survivors"][0]["external"] = False

    def mut_record_and_survivor(c):
        # move a survivor s into the records as a composite (contradictory claim)
        rec = {"s": s_sv, "divisor": None, "divisor_bits": None, "divisor_is_prime": None,
               "divisor_provenance": None, "fermat_base": 2, "mr_witness_base": None,
               "gcd_witness_base": None}
        c["blocks"][str(m_sv)]["records"].append(rec)

    mutations = [
        ("family prime 5 -> 6", mut_family_prime),
        ("family membership list corrupted", mut_family_members),
        ("family_covered list corrupted", mut_family_covered),
        ("explicit divisor +2 (no longer divides q)", mut_bad_divisor),
        ("one record dropped", mut_drop_record),
        ("duplicate record", mut_duplicate_record),
        ("Fermat base 1 (invalid witness base)", mut_fermat_base),
        ("scope multipliers extended without block", mut_scope_multiplier),
        ("counts_total corrupted", mut_counts_total),
        ("survivor list cleared", mut_missing_survivor),
        ("survivor Lucas discriminant d changed", mut_survivor_d),
        ("survivor U((q+1)/r) residue tampered", mut_survivor_residue),
        ("survivor n+1 factorization truncated", mut_survivor_factorization),
        ("survivor external flag flipped", mut_survivor_external),
        ("survivor also inserted as a composite record", mut_record_and_survivor),
    ]
    bad = 0
    for name, f in mutations:
        c = copy.deepcopy(good)
        f(c)
        rc, out, err = run(c)
        status = "REJECTED" if rc != 0 else "ACCEPTED (BUG!)"
        if rc == 0:
            bad += 1
        print("mutation %-52s -> %s" % (name, status))
    assert bad == 0, "%d mutations were accepted by the verifier" % bad
    print("PASS: all %d mutations rejected; verifier checks are load-bearing" % len(mutations))

    # backwards compatibility: the old v1 (m=1) certificate must still verify
    v1 = os.path.join(HERE, "certificate.json")
    if os.path.exists(v1):
        p = subprocess.run(BASE + [v1], capture_output=True, text=True)
        assert p.returncode == 0, ("v1 certificate rejected", p.stdout, p.stderr)
        print("PASS: legacy v1 (m=1) certificate also accepted (exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
