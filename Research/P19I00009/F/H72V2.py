"""Exact f12/h72 owner height 2: historical three-target price and block projection."""
import argparse
import json
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
P=854308671269
FACT=(7,646981,4024507,40043070799)


def floor(x):return len(str(int(x)))-1


def check(B, project=True):
    assert __debug__
    sys.path.insert(0,str(B))
    from Domain import E,O,R,registry,seed
    from H72 import spectrum
    from Emitter78 import HINTS,profile
    import Emitter78 as Em
    from Linear import cost
    rg=registry(); O.owner_registry=lambda:rg
    assert 2 in spectrum()
    rows=seed(72)|{P:2};X,out,D=E.state(rows)
    T,S=R.T,R.SECOND[12];targets=(T,S,P)
    assert all(rg(p) for p in (*rows,*FACT,4737847))
    assert prod(FACT)==R.C.sigma(P,2) and all(D%p==0 for p in (*FACT,4737847))
    hints=tuple(sorted({*HINTS,*FACT,4737847}))
    owners=tuple(p for p in sorted(set(O.primes(3000))|set(hints)) if D%p==0)
    a,b=cost(rows,targets,owners)
    obj={'scope':[12,72,P,2],'three_targets':list(map(str,targets)),
         'gaps':[rows[p]-R.C.valuation(out,p) for p in targets],
         'owners':list(map(str,owners)), 'floors':[floor(a),floor(b)],
         'three_target_high_closed':a>R.B,'three_target_linear_closed':b>R.B,'closed':min(a,b)>R.B}
    if obj['closed'] or not project: return obj
    print('exact three-target phase: '+json.dumps(obj,separators=(',',':')),file=sys.stderr,flush=True)
    # Use B's historical emitter projector read-only, replacing only the
    # authenticated hint inputs in this process. It uses two receivers.
    saved=Em.HINTS
    try:
        Em.HINTS=hints
        data=profile(rows,'exterior')
    finally:Em.HINTS=saved
    obj['historical_two_target_projection']=data
    return obj


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--b-root',type=Path,default=HERE.parent/'B')
    p.add_argument('--check',action='store_true'); p.add_argument('--price-only',action='store_true')
    a=p.parse_args(); z=check(a.b_root.resolve(),not a.price_only)
    if a.check: z0=json.loads((HERE/'H72V2Receipt.json').read_bytes()); assert json.dumps(z,sort_keys=True)==json.dumps(z0,sort_keys=True)
    print(json.dumps(z,indent=2))
