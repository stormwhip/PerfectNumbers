"""Attempt certificate transfer only after exact regeneration of h58 tertiary role boxes."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H58Tertiary import run,P,Q,A
from H60Lattice import digest,certify
from Part58Low import RESIDUAL

SPECS={(2,14):26,(2,16):26,(8,10):36}


def windows(b,c):
    assert (b,c) in SPECS and c in RESIDUAL[b]
    old=A.Carrier.carrier;wide=[]
    def wrap(data,j,col,**kw):
        z=old(data,j,col,**kw);assert z['complete']
        if z['open']:
            s,d,Z=data['blocks'][j];assert j==0 and d==13 and s==data['ts'][0]
            got=[]
            for ids,q in sorted(col.items()):
                v=old(data,j,{ids:q},**kw);assert v['complete'] and len(v['remaining'])==v['open']
                got.extend(v['remaining'])
            assert len(got)==z['open'] and got[:20]==z['remaining']
            for ids,e,lo,hi,cl,ch,m in got:
                wide.append([e,list(ids),lo%m,lo,hi,Z,m,lo,hi,cl,ch,(hi-lo)//m+1,(ch-cl)//m+1])
        return z
    A.Carrier.carrier=wrap
    try:z=run(b,c,'carrier')
    finally:A.Carrier.carrier=old
    assert z['scope']==[12,58,P,2,Q[2],b,A.C[b],c]
    assert not(z['free'] or z['interior'] or z['named'] or z['closed']) and len(wide)==SPECS[b,c]
    return z['scope'],wide


def case(b,c):
    sc,w=windows(b,c);s=digest(w)
    q=json.loads((HERE/'H60LatticeMore4.json').read_bytes())
    return dict(scope=sc,total=len(w),sha=s,closed=False) if q['wide_sha256']!=s else dict(scope=sc,**certify(w,q),closed=True)


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('b',type=int,choices=(2,8));p.add_argument('c',type=int,nargs='+');p.add_argument('--check',action='store_true');a=p.parse_args()
    for c in a.c:
        z=case(a.b,c)
        if a.check:assert z['closed'] and not z['remaining']
        print(json.dumps(z,sort_keys=True),flush=True)


if __name__=='__main__':main()
