"""Tighter prepaid ordinary bank for h18/h16 anonymous linear Euler roles only."""
from argparse import ArgumentParser
from fractions import Fraction
from math import gcd,lcm,prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18Thin import P,Q,R,H,context,init,prime,T,S,O,SIG,factors
from H8Low import H as H8,P8,source as h8source,six_extra as h8six
from Scope import scope
from H20Interior import B,parts,parity,VP,prime64,crt,rectangle,square_count,state
from H20Exterior import windows
import ManyTargets as V


def bank(rows,hints,ts,bans,lower=()):
    # Caller is in anonymous linear Euler branches; all compulsory named
    # owners are ordinary, each odd incoming exponent prepays one extra copy.
    X,out,D=state(rows)
    own={p:VP(D,p) for p in hints if D%p==0}; assert all(prime(p) and p not in rows for p in own)
    pre=prod(p for p,c in own.items() if c%2); Zs=parts(rows,own,D)
    anon=B//(X*pre*(D//max(Zs,default=1)))
    old,sm,hi=V.ratio,V.small_rows,V.high
    ban=prod(bans); floor=dict(lower)
    assert floor.keys()<=own.keys()
    def ratio(p,e,ts,g,rows,out):
        if e%2==0:
            if e<floor.get(p,0) or gcd(SIG(p,e),ban)>1:return None
            if p not in own:
                c=VP(D,p)
                if e<c or X*(D//p**c)*p**e*pre>B:return None
        return old(p,e,ts,g,rows,out)
    V.ratio=ratio
    V.small_rows=lambda ts,g,e,k:sm(ts,g,e,min(anon,k))
    V.high=lambda p,g,k,d,eu:hi(p,g,k if eu else min(k,anon),d,eu)
    try:raw,_,cost,_,g=V.cost(rows,ts,tuple(own),details=True)
    finally:V.ratio,V.small_rows,V.high=old,sm,hi
    assert set(cost)==set(own)
    J=1
    for p,c in own.items():
        e=max(c,floor.get(p,0)); e+=e%2
        while X*D*p**(e-c)<=B:
            z=SIG(p,e)
            if gcd(z,ban)==1 and all(VP(z,q)+VP(out,q)<=k for q,k in rows.items()):break
            e+=2
        else:raise AssertionError('unsupported ordinary owner comparator')
        J*=p**(e-c)
    blocks=[]
    for Z in Zs:
        d=next((e+1 for p,e in rows.items() if e%2==0 and prime64(e+1) and Z%(e+1) and SIG(p,e)%Z==0),1)
        blocks.append((d,Z,parity(Z)))
    return X,D,raw,J,ts,tuple(g),blocks


def examine(key,rows,known,ts,s):
    X,D,raw,J,ts,g,blocks=bank(rows,known,ts,s['absent_bases'],s.get('height_lower_bounds',()))
    G=prod(r for _,_,r in blocks); a=[]
    for d,Z,r in blocks:
        left=0
        if r!=1 and X*D*J*(G//r)<=B:
            k=lcm(4,2*d)
            from itertools import product
            for v in product(*(range(b+1) for b in g)):
                M=prod(p**j for p,j in zip(ts,v)); lo=max(5,2*M-1); hi=min(Z,int(Fraction(B*M*M,raw)))
                if lo>hi:continue
                u,w=crt(-1,M,1,k),crt(-Z,M,Z,k); n=lcm(M,k)
                if None in (u,w):continue
                b=rectangle(Z,n,u,w,lo,hi)
                if b is None:continue
                l,h,c,W=b
                if square_count(Z,l,c,n,1+(h-l)//n,1+(W-c)//n):left+=1
        a.append(dict(index=d,interior_boxes=left))
    U,paths=windows(X,D,raw,J,ts,g,blocks)
    ext=[dict(source=i,coordinates=len(ss),paths=sum(map(len,ss.values()))) for i,ss in enumerate(paths)]
    return dict(scope=key,targets=ts,raw_floor=len(str(int(raw)))-1,
             support=s,interior=a,exterior=ext,
             closed_interior=not any(x['interior_boxes'] for x in a),closed_exterior=not any(x['paths'] for x in ext))


def run(e,*,four=False):
    init(); ex,rows,hints,s=context(e)
    known=set(hints)|set(factors(H))|set(O.primes(3000))
    ts=(T,S,P,R if e==2 else Q) if four else (T,S,R if e==2 else Q)
    return examine([18,H,*[v for pair in ex for v in pair]],rows,known,ts,s)


def h8_context(exact_three=False,*,high=False):
    assert not (exact_three and high)
    init(); f,b=h8source(6)
    extra={3:2} if exact_three else {}
    rows=scope(H8)|{P8:6}|extra
    known=set(f)|set(factors(H8))|set(O.primes(3000))
    s=dict(absent_bases=b)
    if high:
        z=h8six()
        s=dict(absent_bases=z['high_absent_bases'],height_lower_bounds=((3,z['remaining_lower_bound']),(206803,z['high_minimum_206803'])))
    return [18,H8,P8,6,*[q for z in extra.items() for q in z]],rows,known,(T,S,P8),s


def h8_probe(exact_three=False,*,high=False):
    return examine(*h8_context(exact_three,high=high))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('e',type=int,choices=(2,4,6));ap.add_argument('--four',action='store_true');ap.add_argument('--check',action='store_true');b=ap.parse_args()
    z=json.loads(json.dumps(run(b.e,four=b.four)))
    if b.check:
        assert b.four
        data=json.loads((HERE/'H18LinearReceipt.json').read_bytes())
        assert z==next(r for r in data['fibers'] if r['scope'][5]==b.e)
    print(json.dumps(z,indent=2))
