"""Third exact compulsory axis below the h18 primary and secondary squares."""
from argparse import ArgumentParser
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18 import P,Q,R,BASE,FULL
from Axis import exact,axis
from Multi import mixed
from Scope import S,T,SIG,prime,scope


def run():
    assert __debug__ and SIG(S,18)%P==0 and SIG(P,2)%(Q*prod(BASE))==0
    assert all(prime(q) for q in (P,Q,*BASE,*FULL)) and SIG(Q,2)==prod(FULL)
    es,tail=axis(18,R,((P,2),(Q,2)))
    assert es==[1,2,4,5,6,8,9] and tail==19
    results=[]
    for e in es:
        more=((P,2),(Q,2),(R,e)); rows=scope(18)|dict(more)
        z=exact(18,more,BASE)
        assert z['scope']==[18,18,P,2,Q,2,R,e]
        if not z['closed'] and e in (4,6):
            m=mixed(18,rows,BASE,receivers=(T,S,P))
            assert m['scope']==z['scope'] and m['closed']
            z=dict(scope=z['scope'],two_target=z,three_target=m,closed=True)
        results.append(z)
    left=[z['scope'][-1] for z in results if not z['closed']]
    return dict(scope=[18,18,P,2,Q,2],owner=str(R),axis=es,tail=tail,remaining=left,closed=not left,cuts=results)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run()))
    if args.check:assert out==json.loads((HERE/'H18ThirdReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
