"""Re-derive the open leaves of P7f58.partial.v22 from the frozen V22 verifier.

Run: python -I -S -B -X int_max_str_digits=0 Research/P7I00007/Leaves/Export.py
Writes OpenLeaves.json next to this file. The verifier recomputes everything;
nothing is read from search logs.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
LOW = R / 'Dec04Frontier2400' / 'LowKeys'
sys.path[:0] = [str(LOW), str(R / 'ProofTreeV22')]
from BigPrime import load_registry  # noqa: E402
import Verify  # noqa: E402
from Replay import seed  # noqa: E402
from Prepare import Q7  # noqa: E402

assert __debug__
assert Q7 == 4534166740403
cert_path = LOW / 'Certificates' / 'P7f58.partial.v22'
cert = cert_path.read_text(encoding='ascii')
registry = load_registry(LOW / 'Registry.json')
s = seed(7, Q7, 58)
assert s == 'V22SEED1\nbound 2400\nexact 7 18\nexact 4534166740403 58\nban 19\n'
res = Verify.verify_summary(s, cert, registry=registry, collect_open=True)
assert not res.proved and res.closed_leaves == 16453 and res.open_leaves == 667
assert len(res.open_queries) == 667
leaves = []
for idx, (line, depth, st) in enumerate(zip(res.open_lines, res.open_depths, res.open_queries)):
    leaves.append({'index': idx, 'line': line, 'depth': depth,
                   'exact': [[int(p), int(e)] for p, e in st.exact],
                   'present': sorted(int(p) for p in st.present),
                   'ban': sorted(int(p) for p in st.ban)})
out = {'seed': s,
       'certificate_sha256_lf': sha256(cert.replace('\r\n', '\n').encode()).hexdigest(),
       'closed_leaves': res.closed_leaves, 'open_leaves': res.open_leaves,
       'leaves': leaves}
if sys.argv[1:] == ['--check']:
    assert out == json.loads((HERE / 'OpenLeaves.json').read_text(encoding='ascii'))
else:
    assert not sys.argv[1:]
    (HERE / 'OpenLeaves.json').write_text(json.dumps(out, indent=1), encoding='ascii')
print(json.dumps({'open': len(leaves), 'closed': res.closed_leaves,
                  'state_fields': [a for a in dir(res.open_queries[0]) if not a.startswith('_')]}))
