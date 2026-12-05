"""Necessary v5 partition for all remaining positive v3 heights in h1."""
from math import gcd, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1JointPrice import B,F,O,R,state,val
from H1F18 import run as parent


def run(heights):
    par=parent()
    assert set(heights)<=set(par['v3_open']) and len(heights)==len(set(heights))
    reg=O.owner_registry()
    p=5
    all_rows=[]
    sig=R.C.sigma
    small=tuple(O.primes(3000))
    for h in heights:
        assert h>0
        basic={**F,3:h}
        X,out,D=state(basic)
        c=val(D,p)
        assert c>0 and p not in basic and all(reg(x) for x in basic)
        bans=tuple(par['conditional_bans']); ban=prod(bans)
        named={q:val(D,q) for q in small if q not in basic and D%q==0}
        assert 5 in named and all(reg(q) for q in named)
        costs=prod(q for q,d in named.items() if d%2 and q!=p)
        e=max(2,c+c%2); live=[]; cuts={}
        mass=X*(D//p**c)*costs
        while mass*p**e<=B:
            z=sig(p,e)
            reason=None
            if gcd(z,ban)>1:
                reason='absent'
            else:
                rr={**basic,p:e}
                st=state(rr)
                if st is None:
                    reason='fixed_state'
                else:
                    a,b,d=st
                    ords={q:val(d,q) for q in small if q not in rr and d%q==0}
                    ns=prod(q for q,c0 in ords.items() if c0%2)
                    if a*d*ns>B:
                        reason='size'
                    elif b*prod(sig(q,c0+c0%2) for q,c0 in ords.items())>2*a*prod(q**(c0+c0%2) for q,c0 in ords.items()):
                        reason='abundance'
            if reason is None:
                live.append(e)
            else:
                cuts.setdefault(reason,[]).append(e)
            e+=2
        all_rows.append(dict(scope=[18,1,h],owner=5,tail=e,open=live,cuts=cuts))
    return all_rows


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('height',type=int,nargs='+'); opts=cli.parse_args()
    for row in run(opts.height):print(json.dumps(row,sort_keys=True,separators=(',',':')))
