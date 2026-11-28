"""Mutation test of the audited verifier: two tampered certificates must be REJECTED."""
import copy, json, subprocess, sys, tempfile, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKT = HERE.parents[0] / 'Overnight19-46'
VER = PKT / 'verify_certificate.py'
CERT = PKT / 'certificate.json'
BASE = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', str(VER)]


def run(cert):
    fd, path = tempfile.mkstemp(suffix='.json')
    try:
        with os.fdopen(fd, 'w') as fh:
            json.dump(cert, fh)
        p = subprocess.run(BASE + [path, '--no-q12'], capture_output=True, text=True,
                           cwd=str(PKT))
        return p.returncode, p.stdout + p.stderr
    finally:
        os.unlink(path)


good = json.load(open(CERT))
rc, _ = run(good)
print('baseline exit', rc)
assert rc == 0

# mutation 1: wrong weight vector on one joint pair
c1 = copy.deepcopy(good)
c1['joint_exclusions'][0]['weights'] = [1, 1, 1, 1]
rc1, out1 = run(c1)
print('mutation wrong-weights exit', rc1, '(expect non-zero)')
assert rc1 != 0

# mutation 2: replace one listed exclusion by a pair that is NOT excluded
c2 = copy.deepcopy(good)
c2['joint_exclusions'][0] = {'f': 2, 'g': 2, 'weights': [1, 2, 1, 1]}
rc2, out2 = run(c2)
print('mutation non-excluded-pair exit', rc2, '(expect non-zero)')
assert rc2 != 0
print('PASS tamper: both mutations rejected')
