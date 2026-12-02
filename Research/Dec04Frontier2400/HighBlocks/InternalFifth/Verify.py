"""Exact exhaustive internal fifth-power Euler origin replay (31,268):f102."""
from collections import Counter
from functools import cache
from math import gcd, isqrt
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from VerifyJoint import A,B,C,P,S,R,X,crt,lifted

sys.path.insert(0,str(HERE.parents[2]/'GeminiMorning2400'/'Key31x268'))
from Verify31x268 import iroot

D=A*C

Y=P**268*S**101
REBATED=(138902479,104638903,14716545665249,325315045204823183)


@cache
def roots(p,k):
    if k==0:
        return (0,)
    return lifted(p,3,k)+lifted(p,6,k)


@cache
def masses_up_to(p,cap,limit):
    return tuple((k,p**k) for k in range(cap+1) if p**k<=limit)


def verify():
    sys.path.insert(0,str(HERE.parents[2]/'DualKeyBreakthrough2400'/'Theory'))
    from ReserveGrid import improved,getk
    loss=(getk(improved(),268,101)+15)//16
    assert loss==237
    assert all(gcd(q,D*X)==1 and q>10**8 for q in REBATED)
    assert 10**8<R and max(A,C)<10**1000 and gcd(A,C)==gcd(D,X)==1
    assert (P,S)==(31,3229)
    assert all(t%d for t in (P,S,103,269) for d in range(2,isqrt(t)+1))
    assert gcd(6,P-1)==gcd(6,S-1)==6 and 6<P<S
    assert [r for r in range(1,7) if sum(pow(r,e,7) for e in range(6))%7]==[1]
    assert {r for r in roots(P,1) if pow(r,15,P)==1}==set(lifted(P,3,1))
    prem=10**1680
    F=X**40*D**5*Y**78*prem
    G=B**40*2**(2*loss)
    # Cheap safe prefilter. Never discard on the basis of an underestimate.
    ratio=G//F
    out=[]
    for Z,l in ((A,269),(C,103)):
        W=28*l
        assert gcd(W,P*S)==1
        for c in range(1,6):
            power=200-5*c
            # Nielsen: M<=P²S²q²; true c cannot exhaust the non-prime-power block.
            max_nielsen=iroot(G*(P*S)**156//F,power-156)
            cap=min(max_nielsen,iroot(Z//R,c))
            stats=Counter(); hits=[]
            assert F*R**power>G  # the zero true-return coordinate is already scalar-excluded
            for i,Pi in masses_up_to(P,268,P*P*cap):
                for j,Sj in masses_up_to(S,101,S*S*cap):
                    M=Pi*Sj
                    low=max(R,-(-Pi//(P*P)),-(-Sj//(S*S)))
                    if (ratio+1)*M**78<low**power:
                        continue
                    rhs=G*M**78
                    if rhs<F*low**power:
                        continue
                    stats['coordinates_before_CRT']+=1
                    per=W*M
                    for a in lifted(P,3,i) if l==269 and i else roots(P,i):
                        for b in roots(S,j):
                            residue=crt(crt(a,Pi,b,Sj),M,1,W)
                            lo=low+(residue-low)%per
                            if lo>cap or rhs<F*lo**power:
                                continue
                            hi=min(cap,iroot(rhs//F,power))
                            assert lo<=hi
                            stats['affordable_classes']+=1
                            assert gcd(residue,per)==1
                            k=Z*pow(residue,-c,per)%per
                            klo=max(R,-(-Z//hi**c)); khi=Z//lo**c
                            klo+=(k-klo)%per
                            n=(hi-lo)//per+1; nk=max(0,(khi-klo)//per+1)
                            assert min(n,nk)<=1_000_000, ('unresolved direct width',l,c,i,j,n,nk)
                            stats['max_shorter_side']=max(stats['max_shorter_side'],min(n,nk))
                            stats['direct_divisions']+=min(n,nk)
                            if n<=nk:
                                xs=[x for x in range(lo,hi+1,per) if Z%x**c==0]
                            else:
                                xs=[]
                                for k0 in range(klo,khi+1,per):
                                    if Z%k0:
                                        continue
                                    x=iroot(Z//k0,c)
                                    if x**c*k0==Z and lo<=x<=hi and x%per==residue:
                                        xs.append(x)
                            hits.extend((i,j,str(x)) for x in xs)
            assert not hits,(l,c,hits)
            out.append(dict(block=l,multiplicity=c,cap=str(cap),**stats))
            print(out[-1],flush=True)
    assert len(out)==10 and {(r['block'],r['multiplicity']) for r in out}=={(ell,c) for ell in (269,103) for c in range(1,6)}
    print('summary:', {k:sum(r.get(k,0) for r in out) for k in ('coordinates_before_CRT','affordable_classes','direct_divisions')},
          'max side',max(r.get('max_shorter_side',0) for r in out),flush=True)
    return out


def main():
    if not __debug__: raise SystemExit('proof assertions must be enabled')
    data=verify()
    path=HERE/'Receipt.json'
    if len(sys.argv)==3 and sys.argv[1]=='--record':
        with Path(sys.argv[2]).open('x',encoding='utf8') as f:
            json.dump(data,f,indent=2);f.write('\n')
    elif not sys.argv[1:]:
        assert data==json.loads(path.read_bytes())
    else:
        raise SystemExit('usage: Verify.py [--record OUTPUT]')
    print('PASS all internal fifth-power Euler origin cases (including zero true return)',flush=True)


if __name__=='__main__': main()
