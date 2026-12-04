"""Cold independent acceptance of A's exact (16,16,46) stock graft.

Pass its V22 tree and Factor137.json; no producer seed or seed bans are used.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import A, Q, T, arithmetic, registry, seed, sigma, value, verify_summary


def main(tree, prime_data):
    assert __debug__
    rows = ((19,30),(T,2),(Q[2],6),(A,16),(187304926621,16),(137,46))
    packet = value(prime_data)
    reg = registry(packet)
    assert arithmetic(rows)[3] and all(reg(q) for q,_ in rows)
    if 'factors' in packet:
        factors = packet['factors']['46']
        assert len(set(factors)) == len(factors) == 2
        assert all(reg(r) and sigma(137,46)%r==0 for r in factors)
    content = tree.read_text(encoding='ascii')
    digest = sha256(content.encode()).hexdigest()
    assert digest == '132e2c253977a011dcf5d65cdcf7961c476eb3aa3badbe23e162e635afcbd82e'
    v = verify_summary(seed(rows),content,registry=reg,depth_limit=253,collect_open=False)
    assert (v.proved, v.closed_leaves, v.open_leaves) == (True,1,0)
    print(json.dumps({'scope':[2,6,16,16,46], 'closed':1, 'open':0, 'sha256':digest}))


if __name__ == '__main__':
    assert len(sys.argv)==3
    main(*map(Path,sys.argv[1:]))
