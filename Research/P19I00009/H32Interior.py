"""Exact lifted/cofactor inexpensive interior projection for (18,32)."""
from fractions import Fraction
from itertools import product
from math import gcd,prod
from pathlib import Path
import json
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H32Preflight import T,S,R,O,ratio_data,losses,strip,registry,NEW,COMPLETE


def crt(a,b,c,d):
    assert gcd(b,d)==1
    return a+b*((c-a)*pow(b,-1,d)%d)


def prog(a,b,m,k):
    first=a+(k-a)%m
    return first,max(0,(b-first)//m+1)


def run(limit=50_000, *, paid=False, fully=False):
    assert __debug__ and 0<=limit<=100_000
    rows={19:30,T:18,S:32}; known=(206803,1511786519)
    if paid or fully:
        reg=registry();O.owner_registry=lambda:reg
        known+=COMPLETE if fully else (55639,NEW)
    assert all(O.owner_registry()(p) for p in (*rows,*known)) and R.C.sigma(19,30)==T
    X,D,_,g,k,owners,special,_=ratio_data(rows,known)
    A={h:R.C.sigma(S,h) for h in (2,10,32)}
    assert A[32]%(A[2]*A[10])==0
    blocks={d:strip(Z,rows.keys()|owners.keys()) for d,Z in [(19,R.C.sigma(T,18)),(3,A[2]),(11,A[10]),(33,A[32]//(A[2]*A[10]))]}
    assert prod(blocks.values())==strip(D,owners) and all(gcd(Z,d)==1 for d,Z in blocks.items())
    assert all(gcd(Z,Y)==1 for d,Z in blocks.items() for c,Y in blocks.items() if c<d)
    bank,nl,_,_=losses(T,S,g,k,R.B//X,tuple(rows.keys()|owners.keys()),False)
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(owners.values()),bank)
    high=raw/max(1,nl,*[owners[p]/v for p,v in special.items()]); assert high>R.B
    baseline=set(); keep={}; eligible={i:0 for i in blocks}; tried={i:0 for i in blocks}
    for j,v in product(range(g+1),range(k+1)):
        M=T**j*S**v; lo=max(5,2*M-1); hi0=int(R.B*M*M/raw)
        for idx,Z in blocks.items():
            hi=min(Z,hi0)
            if hi<lo or lo*((-Z)%M or M)>Z:continue
            baseline.add((j,v)); eligible[idx]+=1
            # If q|Z then ord_q(base)=idx and q≡1 mod 4*idx.
            # The reciprocal Z/q ≡1 mod 2*idx, since all prime factors are.
            qa,nq=prog(lo,hi,4*idx*M,crt((-1)%M,M,1,4*idx))
            ca,nc=prog((Z+hi-1)//hi,Z//lo,2*idx*M,crt((-Z)%M,M,1,2*idx))
            if min(nq,nc)==0:continue
            if min(nq,nc)>limit:
                keep.setdefault((j,v),[]).append([idx,'long',str(min(nq,nc))]);continue
            trial=(x for x in range(qa,qa+nq*4*idx*M,4*idx*M) if Z%x==0) if nq<=nc else (Z//x for x in range(ca,ca+nc*2*idx*M,2*idx*M) if Z%x==0)
            tried[idx]+=min(nq,nc)
            admissible=[str(q) for q in trial if lo<=q<=hi and q%(4*idx)==1 and (q+1)%(2*M)==0 and pow(2,q-1,q)==1]
            if admissible:keep.setdefault((j,v),[]).append([idx,'witness',admissible])
    return {'scope':[18,32],'named_nonlinear_floor':len(str(int(high)))-1,'initial_pairs':len(baseline),
            'counts_by_index':eligible,'exact_divisions':tried,'remaining_pairs':len(keep),
            'eliminated':[list(k) for k in sorted(baseline-keep.keys())],
            'remaining':[[*k,v] for k,v in sorted(keep.items())]}

if __name__=='__main__':
    paid='--paid' in sys.argv
    fully='--fully-paid' in sys.argv
    z=run(paid=paid,fully=fully)
    if '--check' in sys.argv:
        assert not (paid or fully)
        assert json.loads(json.dumps(z))==json.loads((H/'H32InteriorReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
