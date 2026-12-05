"""Exact compulsory ordinary axis under the h8 fixed Euler and forced 3 square."""
from argparse import ArgumentParser
from math import prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H8EulerOne import H,P8,FULL,run as parent
from Axis import axis,exact
from Scope import SIG,prime

R=1117403378168727779
F2=(1951,89741090540782201,7131343367000971)
PART={4:(271,2351,3271,5051,6841,3000671),6:(211,),
      8:F2,12:(157021619,53620209761)}


def run(only=()):
    assert __debug__ and R in FULL[1] and prod(F2)==SIG(R,2) and all(prime(q) for q in F2)
    a=parent()
    assert a['scope']==[18,H,P8,1] and a['three_exact']==2 and not a['closed']
    absent=a['absent_bases']
    x=((P8,1),(3,2)); hs,tail=axis(H,R,x)
    assert hs==list(range(2,25,2)) and tail==51 and set(only)<=set(hs)
    out=[]
    for e in only or hs:
        f=F2 if e==2 else PART.get(e,())
        assert all(prime(q) and SIG(R,e)%q==0 for q in f)
        z=exact(H,x+((R,e),),FULL[1]+f,banned=absent)
        assert z['scope']==[18,H,P8,1,3,2,R,e]
        out.append(z)
    cut=[z['scope'][-1] for z in out if z['closed']]
    left=[e for e in hs if e not in cut]
    return dict(scope=[18,H,P8,1,3,2],owner=str(R),axis=hs,tail=tail,cuts=out,
                remaining=left,closed=not left)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('only',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    out=json.loads(json.dumps(run(tuple(args.only))))
    if args.check:assert out==json.loads((HERE/'H8EulerAxisReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
