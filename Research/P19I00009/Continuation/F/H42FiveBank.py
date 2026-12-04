"""Price h42 L5 child with independently verified abundance support bans."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Five import branch,options,promote,E,R,V,P,T,S,bank,accepts,cost,known,HINTS,screen


def run(e, *, narrow=False):
    base,q,sp,cut,remaining=branch();assert e in remaining
    rows={**base,q:e};tmp=promote(rows)
    if tmp['closed']:return dict(scope=[12,42,P,5,3,2,q,e],why='abundance',closed=True)
    rows=tmp['rows'];z=options(rows);forbidden=z['banned'];X,o,D=E.state(rows)
    ns=known(rows,D,HINTS);receivers=(T,S,q) if narrow else (T,S,P,q)
    targets=tuple(p for p in receivers if V(o,p)<rows[p]);print(json.dumps(dict(stage='guarded',height=e,bans=len(forbidden),receivers=targets)),flush=True)
    a,b,c=bank.ratio,bank.fermat,bank.cost
    def ratio(p,h,tt,gg,rr,out):
        assert rr==rows
        if p in forbidden:return None
        s=R.C.sigma(p,h)
        if any(s%u==0 for u in forbidden):return None
        return a(p,h,tt,gg,rr,out)
    def primality(p):return p not in forbidden and accepts(p)
    bank.ratio,bank.fermat,bank.cost=ratio,primality,cost
    try:w=screen(rows,targets,ns,layer='first')
    finally:bank.ratio,bank.fermat,bank.cost=a,b,c
    return dict(scope=[12,42,P,5,3,2,q,e],bans=forbidden,**w)

if __name__=='__main__':
    narrow='--narrow' in sys.argv[1:]
    for e in map(int,(x for x in sys.argv[1:] if x!='--narrow')):print(json.dumps(run(e,narrow=narrow)),flush=True)
