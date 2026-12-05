"""Stable exact compulsory-primary covers for the original h14 and h16 cells."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Axis import axis,exact
from Multi import mixed
from Scope import SIG,prime,scope

AX={14:(8697154726449031414182830831431,[2,4,6,8,10,12,14],29),
    16:(899012007566468807002789285468572920085125513,[1,2,4,5,6,8,9],20)}
THREE={14:{8:(),10:(),12:()},
       16:{4:(1716647461,315292933721),6:(176989,3263297353,185416710683,824601508454879),8:()}}


def run(heights=(14,16)):
    assert __debug__ and set(heights)<=AX.keys()
    out=[]
    for h in heights:
        p,hs,tail=AX[h]
        assert (hs,tail)==axis(h,p)
        cuts=[]
        for e in hs:
            x=exact(h,((p,e),))
            assert x['scope']==[18,h,p,e]
            if not x['closed'] and e in THREE[h]:
                fs=THREE[h][e]
                assert all(prime(r) and SIG(p,e)%r==0 for r in fs)
                y=mixed(h,scope(h)|{p:e},fs)
                assert y['scope']==x['scope'] and y['closed']
                x=dict(scope=x['scope'],two_target=x,three_target=y,closed=True)
            cuts.append(x)
        rem=[z['scope'][-1] for z in cuts if not z['closed']]
        out.append(dict(scope=[18,h],owner=str(p),axis=hs,tail=tail,remaining=rem,closed=not rem,cuts=cuts))
    return dict(fibers=out,closed_cells=[x['scope'] for x in out if x['closed']])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('heights',type=int,nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    hs=tuple(args.heights) or (14,16)
    out=json.loads(json.dumps(run(hs)))
    if args.check:
        book=json.loads((HERE/'H1416Receipt.json').read_bytes())
        assert out['fibers']==[r for r in book['fibers'] if r['scope'][1] in hs]
        assert out['closed_cells']==[r for r in book['closed_cells'] if r[1] in hs]
    print(json.dumps(out,indent=2))
