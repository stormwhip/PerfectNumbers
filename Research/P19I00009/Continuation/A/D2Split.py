"""Bounded exact mandatory-owner split on the remaining x12/D2 terminal."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import H,registry,sigma,split,terminal
from TerminalPrice import T,admissible_ratio
from PriceSpeed import small_rows
from math import prod
import json

OWNER=1478243295823077539672966479
FACTORS={2:(3,19,108581341456747,353070780503432874417741984938824011499),
         4:(61,101,3931,10711,77761,298261,8531738367743131),6:(1583,)}


def compute(heights=(4,6,8,10,12,14)):
    assert __debug__
    _,B,st,ar,named,_=terminal(2)
    stats={}; live=[]
    reg=registry(); old,oldreg,small,high=T.ratio,T.O.owner_registry,T.small_rows,T.high
    T.O.owner_registry=registry
    try:
        for e,ch,a in split(B,st,ar,OWNER):
            live.append(e)
            if heights and e not in heights:continue
            h=FACTORS.get(e,()); assert all(reg(p) for p in h)
            assert sigma(OWNER,e)%prod(h)==0
            if e==2:assert sigma(OWNER,e)==prod(h)
            hs=tuple(sorted(p for p in named.keys()|set(h) if a.d%p==0))
            rows=dict(ch.exact)
            targets=tuple(p for p,j in ch.exact if p>(B//a.x).bit_length()+1 and a.sigma%p**j)
            # Unknown contributor bounds: fresh or an exact divisor of D.
            # The caps by the largest peeled source are valid only after
            # checking a coprime decomposition of the unpaid part.
            from math import gcd
            known={p for p in set(hs)|set(T.O.primes(3000)) if a.d%p==0}
            assert all(reg(p) for p in known)
            U=a.d//prod(p**T.R.C.valuation(a.d,p) for p in known)
            blocks=[gcd(U,sigma(p,j)) for p,j in ch.exact]
            assert prod(blocks)==U and all(gcd(z,w)==1 for i,z in enumerate(blocks) for w in blocks[i+1:])
            other_cap=B//(a.x*(a.d//max(blocks)))
            def ratio(r,h,ts,gs,rows,out):
                if r not in known:
                    c=T.R.C.valuation(a.d,r)
                    if h<c or a.x*(a.d//r**c)*r**h>B:return None
                return admissible_ratio(r,h,ts,gs,rows,out)
            T.ratio=ratio
            T.small_rows=lambda ts,gs,e,cap:small_rows(T,ts,gs,e,min(cap,other_cap))
            T.high=lambda p,g,C,d,eu:high(p,g,min(C,other_cap),d,eu)
            data=T.cost(rows,targets,hints=hs)
            if data is None:
                # No claim: a forced named owner may still be an Euler substitute.
                record={'status':'missing ordinary option','closed':False}
            else:
                nonlinear,linear,meta=data
                record={'floors':[len(str(int(q)))-1 for q in (nonlinear,linear)],
                        'closed':min(nonlinear,linear)>B,'meta':{**meta,'worst':list(meta['worst']) if isinstance(meta.get('worst'),tuple) else meta.get('worst')}}
            stats[str(e)]=record
    finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,oldreg,small,high
    assert live==list(range(2,15,2)) and (not heights or set(heights)<=set(live))
    return {'scope':[2,6,2,719850697,12,2,2],'owner':OWNER,'live':live,'records':stats,
            'open':[e for e in live if str(e) not in stats or not stats[str(e)]['closed']]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('height',nargs='*',type=int);p.add_argument('--check',action='store_true')
    a=p.parse_args();z=compute(a.height) if a.height else compute()
    if a.check:
        assert not a.height and z==json.loads(Path(__file__).with_name('D2SplitReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,indent=2))

if __name__=='__main__':main()
