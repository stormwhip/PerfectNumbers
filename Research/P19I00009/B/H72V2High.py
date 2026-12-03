"""Exact all-named input reserve on the high h72/v2/Q branches."""
from math import prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Split import Q,prepare
from Domain import E,O,R
from Linear import cost


def reserve(rows, hints):
    X,out,D=E.state(rows)
    assert not any(e%2 for e in rows.values())
    named=sorted({*hints,*O.primes(3000)}-set(rows))
    book={};empty=[];forced=[]
    for p in named:
        c=R.C.valuation(D,p)
        if not c:continue
        assert O.owner_registry()(p)
        ordinary=euler=None
        blocked=[]
        e=c
        while X*D*p**(e-c)<=R.B:
            if e%2==0 or (e%4==1 and p%4==1):
                sigma=R.C.sigma(p,e)
                excess=[(t,R.C.valuation(out,t)+R.C.valuation(sigma,t),f)
                        for t,f in rows.items() if R.C.valuation(out,t)+R.C.valuation(sigma,t)>f]
                if excess:blocked.append((e,excess))
                elif e%2==0 and ordinary is None:ordinary=e
                elif e%2 and euler is None:euler=e
            e+=1
        if ordinary is None:
            forced.append(p)
            if euler is None:empty.append(p)
        book[p]=(c,ordinary,euler,e,blocked)
    if empty or len(forced)>1:
        return {'closed':True,'no_role':empty,'forced_euler':forced,'witness':{p:book[p] for p in forced}}
    best=None
    for q in (None,*book):
        if forced and q!=forced[0]:continue
        heights=[a[2 if p==q else 1] for p,a in book.items()]
        if any(h is None for h in heights):continue
        reserve=X*D*prod(p**(h-a[0]) for h,(p,a) in zip(heights,book.items()))
        best=reserve if best is None else min(best,reserve)
    assert best is not None
    return {'closed':best>R.B,'mass_floor':len(str(best))-1}


def main(*, middle=False, lower=False):
    assert not (middle and lower)
    parent,targets,owners,heights=prepare()
    cuts=[]
    for h in ((16,14,12,10) if lower else (22,20,18) if middle else (32,26,24)):
        rows={**parent,Q:h};z=reserve(rows,owners)
        if not z['closed']:
            ans=cost(rows,targets,owners)
            z.update(closed=ans is not None and min(ans)>R.B,
                     price_floors=None if ans is None else [len(str(int(a)))-1 for a in ans])
        if z['closed']:cuts.append(h)
        print(json.dumps(dict(height=h,**z)),flush=True)
    prior={24,26,28,30,32} if middle else {18,20,22,24,26,28,30,32} if lower else {28,30}
    assert sorted(cuts)==([16] if lower else [18,20,22] if middle else [24,26,32])
    print(json.dumps(dict(new_cuts=sorted(cuts),remaining_with_predecessor=sorted(set(heights)-prior-set(cuts)))),flush=True)

if __name__=='__main__':
    assert sys.argv[1:] in ([],['--middle'],['--lower'])
    main(middle='--middle' in sys.argv,lower='--lower' in sys.argv)
