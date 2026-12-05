"""Scope-local interior and exterior projections for the last h6 Q square."""
import argparse,json,sys
from fractions import Fraction
from itertools import product
from math import gcd,lcm,prod
from pathlib import Path
from subprocess import run as child
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6Nested import P,Q,hints_for,more,prime,Scope,init
from LowF18 import B,T,S,VP,state,scope,sigma
from Axis import parts,parity
import ManyTargets as M
from H20Interior import crt,rectangle,square_count
from H20Exterior import windows

KEY=[18,6,P,6,Q,2]

def context(four=False,*,prepaid=True):
    assert __debug__; init();Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:6,Q:2};assert sigma(P,6)%Q==0 and all(prime(p) for p in rows)
    X,Y,D=state(rows); hints=set(hints_for(6)+more(Q,2)+Scope.factors(6)+tuple(Scope.O.primes(3000)))
    own={p:VP(D,p) for p in hints if D%p==0};assert all(prime(p) and p not in rows for p in own)
    ts=(T,S,P,Q) if four else (T,S,Q)
    g=tuple(rows[p]-VP(Y,p) for p in ts)
    Zs=parts(rows,own,D)
    # For the linear Euler cases every non-Euler row is ordinary, so safely
    # preserve independent named top-ups when pruning ordinary rebate rows.
    odd_extra=prod(p for p,c in own.items() if c%2)
    pre=B//(X*odd_extra)
    cap=pre//(D//max(Zs)) if Zs else pre//D
    old,sm,hi=M.ratio,M.small_rows,M.high
    def ratio(p,e,ts,g,rs,out):
        if p not in own and e%2==0:
            c=VP(D,p)
            if e<c or X*(D//p**c)*p**e*odd_extra>B:return None
        return old(p,e,ts,g,rs,out)
    # These tightened caps are safe for the ordinary rebate bank; the odd
    # nonlinear refund is intentionally unused by these two linear checks.
    if prepaid:
        M.ratio=ratio
        M.small_rows=lambda ts,g,e,k:sm(ts,g,e,min(k,cap))
        M.high=lambda p,g,k,d,eu:hi(p,g,k if eu else min(k,cap),d,eu)
    try:raw,_,oc,_,caps=M.cost(rows,ts,tuple(own),details=True)
    finally:M.ratio,M.small_rows,M.high=old,sm,hi
    assert tuple(caps)==g and set(oc)==set(own)
    U=B//(X*D); J=1
    for p,c in own.items():
        e=c+c%2
        while p**(e-c)<=U:
            z=sigma(p,e)
            if all(VP(z,q)+VP(Y,q)<=k for q,k in rows.items()):break
            e+=2
        else:return None
        J*=p**(e-c)
    b=[]
    for Z in parts(rows,own,D):
        d=next((e+1 for p,e in rows.items() if e%2==0 and Scope.prime64(e+1) and Z%(e+1) and sigma(p,e)%Z==0),1)
        b.append((d,Z,parity(Z)))
    return X,D,raw,J,ts,g,b

def interior(X,D,raw,J,ts,g,blocks,limit,*,boxes=False):
    res=[]; wide=[]; tested=0; z0=prod(u for _,_,u in blocks)
    for d,Z,u in blocks:
        if u==1 or X*D*J*(z0//u)>B:continue
        k=lcm(4,2*d)
        for v in product(*(range(a+1) for a in g)):
            M=prod(p**i for p,i in zip(ts,v));lo=max(5,2*M-1);hi=min(Z,int(Fraction(B*M*M,raw)))
            if lo>hi:continue
            r,c=crt(-1,M,1,k),crt(-Z,M,Z,k);m=lcm(M,k)
            R=rectangle(Z,m,r,c,lo,hi) if None not in (r,c) else None
            if R is None:continue
            l,h,x,y=R; n=1+(h-l)//m; f=1+(y-x)//m
            if not square_count(Z,l,x,m,n,f):continue
            if min(n,f)<=limit:
                tested+=min(n,f); vals=range(l,h+1,m) if n<=f else (Z//a for a in range(x,y+1,m) if Z%a==0)
                if not any(l<=q<=h and Z%q==0 and Z%(q*q) and tuple(VP((q+1)//2,p) for p in ts)==v and pow(2,q-1,q)==1 for q in vals):continue
            res.append((d,v,min(n,f)))
            if boxes:wide.append([2,list(v),r,lo,hi,Z,m,l,h,x,y,n,f])
    summary={d:sum(k==d for k,_,_ in res) for d,_,_ in blocks}
    return dict(tested=tested,remaining_count=len(res),by_block=summary,remaining=res,closed=not res,**({'boxes':wide} if boxes else {}))

def exterior(X,D,raw,J,ts,g,blocks,limit,only=None,carrier_tail=None,details=False,per_class=64,exploratory_range=None,split_by_return=False):
    U,paths=windows(X,D,raw,J,ts,g,blocks);sources=[]
    assert only is None or set(only)<=set(range(len(U)))
    for i,(u,ss) in enumerate(zip(U,paths)):
        if only is not None and i not in only:continue
        x=dict(source=i,coordinates=len(ss),paths=sum(map(len,ss.values())))
        if not ss:sources.append(x|dict(closed=True));continue
        if i==0:sources.append(x|dict(closed=False,guard='disjoint'));continue
        k,Z,_=blocks[i-1]; b=(B//X).bit_length()+1
        if k==19 and carrier_tail is not None:
            # The exact H1 carrier bound applies to this same Z and any
            # ordinary row under the relaxed H1 cap (h6 X is larger).
            cz, jmax=carrier_tail;assert Z==cz and ts[0]==T
            gone={v for v in ss if v[0]>jmax};ss={v:w for v,w in ss.items() if v not in gone}
            x.update(tail_filtered=len(gone),tail_retained=len(ss))
            if not ss:sources.append(x|dict(closed=True));continue
        if exploratory_range is not None:
            lo,hi=exploratory_range
            omitted=sum(not lo<=v[0]<=hi for v in ss)
            ss={v:w for v,w in ss.items() if lo<=v[0]<=hi}
            x.update(exploratory_range=[lo,hi],omitted_coordinates=omitted)
            if not ss:sources.append(x|dict(closed=not omitted));continue
        if k==1 or gcd(Z,prod(ts)*2*k)>1 or min(ts)<=b or min(a for w in ss.values() for _,a,_ in w)<=b:
            sources.append(x|dict(closed=False,guard='carrier assumptions'));continue
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE.parent/'C'/'CarrierMITM.py')]
        groups=[{v:w for v,w in ss.items() if v[0]==j} for j in sorted({v[0] for v in ss})] if split_by_return else [ss]
        scans=[]
        for group in groups:
            z=json.loads(child(cmd,check=True,text=True,input=json.dumps([ts,k,Z,u,list(group.items()),limit,per_class,details]),stdout=-1).stdout)
            scans.append(z)
        sources.append(x|dict(closed=all(z['closed'] for z in scans) and not x.get('omitted_coordinates',0),**({'scans':scans} if split_by_return else {'scan':scans[0]})))
    return dict(sources=sources,closed=len(sources)==len(U) and all(r['closed'] for r in sources))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('role',choices=('interior','exterior'));a.add_argument('--cap',type=int,default=300000);a.add_argument('--four',action='store_true');a.add_argument('--check-sources',action='store_true');a.add_argument('--boxes',action='store_true');p=a.parse_args()
    if p.check_sources:assert p.role=='exterior' and p.cap==300000
    z=context(p.four or p.check_sources);assert z is not None and p.cap>=0
    r=interior(*z,p.cap,boxes=p.boxes) if p.role=='interior' else exterior(*z,p.cap,only=(0,2) if p.check_sources else None)
    if p.check_sources:
        assert [d for d,_,_ in z[-1]]==[19,3]
        a,b=r['sources']; assert a==dict(source=0,coordinates=0,paths=0,closed=True)
        assert b['source']==2 and b['coordinates']==98 and b['paths']==800
        assert b['closed'] and not any(b['scan'][k] for k in ('guarded','hit_guard','oversize','divisors'))
    def decimal_floor(x):return len(str(int(x)))-1
    print(json.dumps(dict(scope=KEY,role=p.role,targets=z[4],raw_floor=decimal_floor(z[2]),**r),sort_keys=True))
