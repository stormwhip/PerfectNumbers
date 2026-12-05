"""Scope-locked third/fourth owner geometry for [12,48,854308671269,2,40043070799,2]."""
from argparse import ArgumentParser
from functools import cache
from math import prod
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'B'))
import H58Fourth as W
from H58Fifth import FACT,FACT2,SIXTH_FACT
from H48Nested import E,O,R,known,abund,reserve,P,T,S,initial,SHORT,F,K
from Scope import registry
from TightBank import cost
from PrimeFilter import accepts
import Carrier

Q=40043070799
ROOT=(12,48,854308671269,2,Q,2)
THIRD=3531409562053
LOWS=(2,4,6,8,10)

@cache
def root():
    parent,q,axis=initial(2);assert q==Q and 2 in axis
    rows={**parent,Q:2};facts=K[2,2]
    assert __debug__ and P==ROOT[2] and rows=={19:30,T:12,S:48,P:2,Q:2}
    assert R.B==10**2400 and facts==(3,7,21621577,THIRD) and prod(facts)==R.C.sigma(Q,2)
    assert all(O.owner_registry()(x) for x in facts) and R.C.valuation(E.state(rows)[2],THIRD)==1
    return rows,(*SHORT,378869,*F[2],*facts),E.split(rows,THIRD)

def paid(rows,p):
    X,_,D=E.state(rows);c=R.C.valuation(D,p);assert c>0 and O.owner_registry()(p)
    q=X*(D//p**c);z=c
    while q*p**z<=R.B:z+=1
    axis=E.split(rows,p)
    assert all(c<=h<z for h in axis)
    return z,axis

@cache
def fourth(h):
    r,hs,axis=root();assert h in LOWS and h in axis
    fact,name=((R.C.sigma(THIRD,10),),'H58R10Prime.json') if h==10 else (W.SPEC[2][1],'H58LowFourthPrimes.json') if h==4 else W.NEW[h]
    r={**r,THIRD:h};base=O.owner_registry();add=registry((HERE.parent/'B'/name,));authenticate=lambda n:base(n) or add(n)
    assert prod(fact)==R.C.sigma(THIRD,h) and all(authenticate(x) for x in fact)
    O.owner_registry=lambda:authenticate
    v=max(fact);return r,(*hs,*fact),v,paid(r,v)

def context(h,k):
    r,hs,ax=root();assert h in ax
    s=[*ROOT,THIRD,h];p=THIRD
    if k is not None:
        r,hs,p,(_,ax)=fourth(h);assert k in ax;r={**r,p:k};s.extend((p,k))
    else:r={**r,p:h}
    return r,hs,p,s

@cache
def descendant(h,sixth=False):
    assert h in (2,4) and (not sixth or h==2)
    if sixth:r,hs,p,s,(_,ax)=descendant(h);assert 2 in ax;facts=SIXTH_FACT;file='H58SixthPrime.json'
    else:r,hs,p,s=context(h,2);facts=FACT2 if h==2 else FACT;file='H58FifthPrimes.json'
    base=O.owner_registry();add=registry((HERE.parent/'B'/file,));authenticate=lambda n:base(n) or add(n)
    assert prod(facts)==R.C.sigma(p,2) and all(authenticate(q) for q in facts)
    O.owner_registry=lambda:authenticate
    if sixth:r={**r,p:2};s=[*s,p,2]
    q=max(facts)
    return r,(*hs,*facts),q,s,paid(r,q)

def price(h,k,mode,scan=0):
    return bound(*context(h,k),mode,scan)

def bound(r,hs,p,s,mode,scan=0,windows=None):
    _,out,D=E.state(r)
    peels={
        (THIRD,12):(2731,3988443188003),
        (45680782032831108670831,6):(99961,),
    }.get((p,r[p]),())
    assert all(O.owner_registry()(q) and R.C.sigma(p,r[p])%q==0 for q in peels)
    n=known(r,D,(*hs,*peels))
    lower=abund(r,D,n)
    if lower>2:return dict(scope=s,closed=True,why='abundance')
    if not any(e%2 for e in r.values()):
        z=reserve(r,n)
        if z['closed']:return dict(scope=s,why='reserve',**z)
    pool={'p':(P,), 'q':(P,Q),'r':(P,p),'wide':(P,Q,THIRD,p)}[mode]
    ts=tuple(t for t in dict.fromkeys((T,S,*pool)) if r[t]>R.C.valuation(out,t))
    old=Carrier.V.cost,Carrier.V.fermat
    Carrier.V.fermat=accepts
    try:
        b=cost(r,ts,n,details=True)
        if b is None:return dict(scope=s,closed=any(e%2 for e in r.values()),why='ordinary vacancy')
        f0=len(str(int(b[0]/b[1])))-1;data=dict(scope=s,mode=mode,targets=ts,floor=f0)
        if b[0]<=R.B*b[1]:return dict(data,closed=False,why='raw')
        # TightBank omits a possible height-one Euler owner. Its standalone
        # quotient is final only after the Euler owner has already been fixed.
        if any(e%2 for e in r.values()):
            assert b[1]==1
            return dict(data,closed=True,why='strict')
        if not scan:return dict(data,closed=False,why='linear cover needed')
        def memo(rows,targets,names,*,details):
            assert r==rows and ts==targets and n==names and details
            return b
        Carrier.V.cost=memo
        z=Carrier.output(r,ts,n)
    finally:Carrier.V.cost,Carrier.V.fermat=old
    en,pairs,free,_,cuts=Carrier.project(z)
    stats=dict(free=len(free),named=len(z['named_open']),interior=len(z['interior']))
    boxes=[]
    if not any(stats.values()):
        for j,v in enumerate(en):
            if not v:continue
            a=Carrier.carrier(z,j,v,budget=scan);boxes.append(a)
            if windows is None or not a['open']:continue
            assert a['complete'];_,_,Z=z['blocks'][j];all_rows=[]
            for ids,q0 in sorted(v.items()):
                x=Carrier.carrier(z,j,{ids:q0},budget=scan)
                assert x['complete'] and x['open']==len(x['remaining'])
                all_rows.extend(x['remaining'])
            assert len(all_rows)==a['open'] and all_rows[:20]==a['remaining']
            for ids,e,l,u,c,v,m in all_rows:
                windows.append([e,list(ids),l%m,l,u,Z,m,l,u,c,v,1+(u-l)//m,1+(v-c)//m])
    return dict(data,**stats,pairs=pairs,cuts=cuts,en=[len(v) for v in en],scans=[(a['complete'],a['open'],a['stats']) for a in boxes],closed=not any(stats.values()) and all(a['complete'] and not a['open'] for a in boxes))

def main():
    ap=ArgumentParser(description=__doc__);ap.add_argument('h',type=int,nargs='*');ap.add_argument('--below',type=int,choices=LOWS);ap.add_argument('--depth',type=int,choices=(4,5,6),default=4);ap.add_argument('--mode',choices=('p','q','r','wide'),default='q');ap.add_argument('--scan',type=int,default=0);ap.add_argument('--axis',action='store_true');a=ap.parse_args()
    if a.depth>4:
        r,hs,p,s,(tail,ax)=descendant(a.below,a.depth==6)
        print(json.dumps(dict(scope=s,owner=p,axis=ax,tail=tail),sort_keys=True),flush=True)
        if not a.axis:
            for k in a.h or ax:
                assert k in ax
                z=bound({**r,p:k},hs,p,[*s,p,k],a.mode,a.scan)
                print(json.dumps(z,sort_keys=True),flush=True)
        return
    if a.axis:
        r,_,ax=root();print(json.dumps(dict(scope=ROOT,owner=THIRD,paid=paid(r,THIRD),children=[(h,*fourth(h)[2:]) for h in LOWS]),sort_keys=True),flush=True);return
    ax=root()[-1] if a.below is None else fourth(a.below)[-1][-1]
    for k in a.h or ax:
        try:z=price(k,None,a.mode,a.scan) if a.below is None else price(a.below,k,a.mode,a.scan)
        except AssertionError as err:
            z=dict(scope=context(k,None)[-1] if a.below is None else context(a.below,k)[-1],closed=False,why='guard',trace=repr(err));import traceback;traceback.print_exc()
        print(json.dumps(z,sort_keys=True),flush=True)

if __name__=='__main__':main()
