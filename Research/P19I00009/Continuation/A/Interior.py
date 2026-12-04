"""Cold interior (unnamed linear Euler) bounds for the six open anchor-22 triples."""
import argparse
from hashlib import sha256
from itertools import product
import json
from math import gcd,isqrt,lcm,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
H=HERE.parents[1]
sys.path.insert(0,str(H/'G'))
from X36Interior import crt,rectangle,square_count
sys.path.insert(0,str(H/'D'))
import ExteriorH6 as V
from Anchor22 import x4_rule

FACTORS={2:(37,61),4:(11,31,14621),6:(43,256128979),8:(19,37,61,567332587),
         10:(134707,398959160491),12:(53,2237,14050609,71265169)}


def at22(height):
    V.ROWS.clear(); V.ROWS.update({19:30,V.T:2,V.S:6,V.A:22,47:height})
    V.TARGETS=(V.S,V.A,V.T)
    reg=V.K.T.O.owner_registry()
    C=V.R.C
    assert V.K.theorem() and all(reg(p) for p in (*V.ROWS,*FACTORS[height],7,23))
    assert prod(FACTORS[height])==C.sigma(47,height)
    p=V.R.HERE/'Paired/H6Overlay2Receipt.json'
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='7ef8acefe560dc58635a8385ab84fca185c00390e004154c074d2809cb706390'
    pivot,hs=json.loads(raw)['remaining']['22']; assert pivot==47 and height in hs
    X,out,D=V.state(V.ROWS)
    supply=tuple(r for r in FACTORS[height] if r not in V.ROWS and D%r==0) if height!=2 else ()
    admissible=x4_rule() if height==4 else V.K.admissible_ratio
    old=V.K.T.ratio; V.K.T.ratio=admissible
    try:price,_,owners,_,gaps=V.K.T.cost(V.ROWS,V.TARGETS,hints=supply,details=True)
    finally:V.K.T.ratio=old
    cols,lows=V.column_data(owners,X,out,D,admissible)
    parts=[]
    for r,d in ((V.S,7),(V.A,23)):
        Z=V.strip(C.sigma(r,d-1), V.ROWS.keys()|owners.keys())
        assert Z>1 and Z%d and r%d!=1
        parts.append((d,Z))
    assert gcd(parts[0][1],parts[1][1])==1 and prod(Z for _,Z in parts)==V.strip(D,owners)
    return price,gaps,parts,X,D,prod(lows.values())


def compute22(height,scan):
    price,gaps,parts,X,D,E=at22(height)
    prior_name='Anchor22Receipt.json' if height==2 else f'Anchor22X{height}{"Bans" if height==4 else ""}Receipt.json'
    prior=json.loads((H/'D'/prior_name).read_bytes())
    pending=[]; stats=[]
    for d,Z in parts:
        s=dict(index=d,old=0,crt_empty=0,parity_empty=0,square_empty=0,divisor_empty=0,remaining=0,divisions=0)
        # Since q is the only Euler row and q divides this block, any nonsquare
        # outside block contains an odd-valuation prime whose ordinary top-up
        # is at least the verified roughness bound.
        other=next((k,W) for k,W in parts if k!=d)
        k,W=other
        extra=1 if isqrt(W)**2==W else next((r for r in range(2*k+1,100001,2*k) if W%r==0),100001)
        if isqrt(Z)**2==Z: extra=0  # no valuation-one prime possible here
        for ix in product(*(range(g+1) for g in gaps)):
            M=prod(t**j for t,j in zip(V.TARGETS,ix)); q0=max(3,2*M-1)
            hi=min(Z, V.B*M*M*price.denominator//price.numerator)
            was,n=V.internal_possible(Z,M,d,q0,hi) if q0<=hi else (False,0)
            if not was: continue
            s['old']+=1
            if extra==0 or X*D*E*extra>V.B:
                s['parity_empty']+=1; continue
            # q is linear Euler, q divides D exactly once and is not a named
            # owner. Its reciprocal cofactor must inherit the same order and
            # carry the residue mod 4 that follows from q == 1 mod 4.
            a=lcm(4,2*d); m=lcm(M,a)
            r,c=crt(-1,M,1,a),crt(-Z,M,Z,a)
            assert r is not None and c is not None and gcd(r,m)==1
            box=rectangle(Z,m,r,c,q0,hi)
            if box is None: s['crt_empty']+=1; continue
            lo,hi,cl,ch=box
            n,k=(hi-lo)//m+1,(ch-cl)//m+1
            if not square_count(Z,lo,cl,m,n,k):
                s['square_empty']+=1;continue
            if min(n,k)<=scan:
                cand=range(lo,hi+1,m) if n<=k else (Z//w for w in range(cl,ch+1,m) if Z%w==0)
                s['divisions']+=min(n,k)
                if not any(lo<=q<=hi and Z%q==0 and Z%(q*q) and pow(2,q-1,q)==1 for q in cand):
                    s['divisor_empty']+=1;continue
            pending.append([d,list(ix),lo,hi,cl,ch,m]);s['remaining']+=1
        assert s['old']==sum(s[key] for key in ('crt_empty','parity_empty','square_empty','divisor_empty','remaining'))
        stats.append(s)
    assert sum(s['old'] for s in stats)==prior['internals']
    ans=dict(scope=[2,6,22,47,height],role='unnamed interior linear Euler',scan=scan,
             blocks=stats,remaining=len(pending),whole_triple_closed=False,
             residual_sha256=sha256(json.dumps(pending,separators=(',',':')).encode()).hexdigest())
    return ans,pending


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('height',type=int,nargs='*',metavar='X')
    p.add_argument('--scan',type=int,default=10000)
    p.add_argument('--check',action='store_true');p.add_argument('--windows',action='store_true')
    a=p.parse_args(); assert 0<=a.scan<=100000
    assert len(a.height)==len(set(a.height)) and set(a.height)<=FACTORS.keys()
    rows=[]
    for h in sorted(a.height or FACTORS):
        result,windows=compute22(h,a.scan)
        rows.append(dict(result,windows=windows) if a.windows else result)
    if a.check:
        frozen=json.loads((HERE/'InteriorReceipt.json').read_bytes())
        assert rows==[row for row in frozen if row['scope'][-1] in (a.height or FACTORS)]
    print(json.dumps(rows,sort_keys=True))

if __name__=='__main__':main()
