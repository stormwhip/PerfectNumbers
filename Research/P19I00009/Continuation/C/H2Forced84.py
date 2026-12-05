"""Resolve e=84 mandatory-Euler guard by forcing the unique legal exact height."""
from argparse import ArgumentParser
from pathlib import Path
from functools import cache
from math import gcd,prod
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Axis,H2Axis as A,H18Linear as L
from Scope import B,O,T,S,SIG,VP,scope,prime,factors,PrimeRegistry,state
from DoubleSupport import support

Q=7017634237206000865852325780917


def run():
    assert __debug__
    d=json.loads((HERE/'H2Data.json').read_bytes());reg=PrimeRegistry(d['ecpp'])
    @cache
    def auth(q):return prime(q) or reg(q)
    old=Axis.prime,O.owner_registry;Axis.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p,e=A.H,A.P,84;key=[18,h,p,e];rs=scope(h)|{p:e};assert p in factors(h) and auth(p) and auth(Q)
        X,out,D=state(rs);assert SIG(p,e)%Q==0 and D%Q==0
        fs={q for j,t in d['factors'].items() if (e+1)%(int(j)+1)==0 for q in t}
        ks=tuple(sorted(q for q in fs|set(factors(h))|set(O.primes(3000)) if q not in rs and D%q==0));assert Q in ks and all(auth(q) for q in ks)
        s=support(rs,ks,auth);ban=prod(s['absent_bases']);assert s['absent_bases']==[5,7]
        axis,tail=Axis.axis(h,Q,((p,e),),auth=auth);ok=[i for i in axis if gcd(SIG(Q,i),ban)==1];assert ok==[1]
        rr=rs|{Q:1};new=state(rr)
        if new is None:return dict(scope=key,owner=Q,axis=axis,tail=tail,allowed=ok,closed=True,reason='fixed-state contradiction')
        _,out2,D2=new
        dd=json.loads((HERE/'H2DescData.json').read_bytes());f=dd['factors']['16']['1'];assert SIG(Q,1)==prod(f) and all(auth(q) for q in f)
        ks2=tuple(sorted(q for q in set(ks)|set(f) if q not in rr and q!=2 and D2%q==0));s2=support(rr,ks2,auth)
        if s2['abundant']:return dict(scope=key,owner=Q,axis=axis,tail=tail,allowed=ok,support=s,support2=s2,closed=True,reason='strict partial abundance')
        c=Axis.exact(h,((p,e),(Q,1)),ks2,banned=s2['absent_bases']);assert c['scope']==key+[Q,1]
        w=L.V.cost(rr,(T,S,p),ks2,details=True)
        strict=False;floor=None
        if w is not None:
            raw,discount,*_=w;assert discount==1;strict=raw>B;floor=len(str(int(raw)))-1
        return dict(scope=key,owner=Q,axis=axis,tail=tail,allowed=ok,support=s,support2=s2,cut=c,triple_floor=floor,closed=bool(strict or c['closed']))
    finally:Axis.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();d=json.loads(json.dumps(run()))
    if a.check:assert d==json.loads((HERE/'H2Forced84Receipt.json').read_bytes())
    print(json.dumps(d,indent=2))
