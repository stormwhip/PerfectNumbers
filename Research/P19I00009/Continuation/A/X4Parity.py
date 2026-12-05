"""Coprime cyclotomic parity prepayment on the anchor-2/x4 joint grid."""
import argparse,json,sys
from math import gcd,isqrt,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4GridPrice import branch,cert,classes,T


def cyclotomic(q,n):
    d={}
    for k in range(1,n+1):
        if n%k:continue
        den=prod(z for h,z in d.items() if k%h==0)
        x,r=divmod(q**k-1,den);assert not r
        d[k]=x
    return [(k,Z) for k,Z in d.items() if k!=1]


def blocks(st,c,n):
    D=c.d//prod(q**v for q,v in n.items())
    raw=[(k,gcd(D,Z)) for q,e in st.exact for k,Z in cyclotomic(q,e+1)]
    z=[(k,Z) for k,Z in raw if Z>1]
    if prod(Z for k,Z in z)!=D or any(gcd(Z,k)!=1 or k%2==0 for k,Z in z):return None
    if any(gcd(Z,W)!=1 for i,(k,Z) in enumerate(z) for ell,W in z[i+1:]):return None
    return z


def minimum(Z,k):
    # Every prime divisor of the peeled block has exact order k and is odd.
    # All residue-class integers checked, not just probable primes.
    for r in range(2*k+1,100001,2*k):
        if Z%r==0:return r
    return 100001


def run(e,f):
    sc,B,st,c,bank,bans=branch(e,f);n={q:T.R.C.valuation(c.d,q) for q in bank if c.d%q==0}
    assert all(cert(q) for q in n)
    z=blocks(st,c,n)
    if z is None:return dict(scope=sc,closed=False,status='block guard')
    r=[1 if isqrt(Z)**2==Z else minimum(Z,k) for k,Z in z]
    P=prod(r);out=[]
    for eu,(_,J) in classes(B,st,c,tuple(sorted(n)),bans).items():
        paid=c.x*c.d*prod(q**(E[0]-n[q]) for q,E in J.items())
        # If the Euler base is unnamed and lies in any residual block, waive
        # its entire parity reserve; otherwise all reserves remain compulsory.
        paid*=P//max(r,default=1) if eu is None else P
        out.append((eu,paid))
    assert set(n).isdisjoint(dict(st.exact))
    return dict(scope=sc,closed=all(v>B for eu,v in out),floors=[[eu,len(str(v))-1] for eu,v in out],
                blocks=[[k,len(str(Z)),u] for (k,Z),u in zip(z,r)])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pair',nargs=2,type=int);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run(*a.pair)
    if a.check:assert z==json.loads(Path(__file__).with_name('X4Parity'+'x'.join(map(str,a.pair))+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
