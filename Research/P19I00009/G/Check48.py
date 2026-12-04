"""Cold verification of A's promoted (16,16,48) packet and its exact ban proof."""
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import A, Q, T, arithmetic, registry, seed, sigma, value, verify_summary, vp


def main(path):
    assert __debug__
    pack = value(path)
    reg = registry(pack)
    prefix = ((19,30),(T,2),(Q[2],6))
    fixed_out = prod(sigma(q,e) for q,e in prefix)
    assert all(reg(q) for q in (3,5,13,43)) and all(fixed_out%q==0 for q in (3,13,43))
    # If 5 is present, check every allowed low-prime Euler placement.
    for eu in (None,5,13):
        sub = ((19,30),*((q,1 if q==eu else 2) for q in (3,5,13,43)))
        assert prod(Fraction(sigma(q,e),q**e) for q,e in sub)>2
    expected = {
        36: (8,'2966107b9e8c8c5ac54f29e571bf6323c72fd6648525943ea8e1383a9aaa6613'),
        42: (1,'c4ffcd9771afd013eb19d96557a327c5708102f6bf6068d89317eba72947e610'),
        48: (56,'598d0975d7aa69c585800169bbaeb20b7a784681af2cb091ce23f8c6c63da419'),
    }
    for i,(leaves,hash_) in expected.items():
        key = f'KGe16x16I{i}'
        if i != 48 and key not in pack['rows']:
            continue  # the earlier promotion contains only 46 and 48
        rows = (*prefix,(A,16),(187304926621,16),(137,i))
        _, out, _, live = arithmetic(rows)
        assert live and all(reg(p) for p,_ in rows) and vp(out,3)<3
        tree = pack['rows'][key]
        digest = sha256(tree.encode()).hexdigest()
        assert digest==hash_
        v = verify_summary(seed(rows)+'ban 5\n',tree,registry=reg,depth_limit=253,collect_open=False)
        assert (v.proved,v.closed_leaves,v.open_leaves)==(True,leaves,0)
        print(json.dumps({'scope':[2,6,16,16,i],'closed':leaves,'open':0,'sha256':digest,'deduced_ban':[5]}))


if __name__=='__main__':
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
