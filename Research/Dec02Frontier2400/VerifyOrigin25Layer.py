"""Exact remaining Euler-base census for origin exponent 25."""
from pathlib import Path
import json,sys
from math import gcd,isqrt,prod
from functools import cache
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyOrigin61 import X,Y,D,P,S,B,prime,sha256
from FastOriginNet import net


def pocklington(n,proof):
    if n<2**64:
        assert not proof and prime(n);return
    assert proof and len({r[0] for r in proof})==len(proof)
    F=1
    for p,e,a,sub in proof:
        assert 1<p<n and e>=1 and 1<a<n
        pocklington(p,sub)
        F*=p**e
        assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
    assert (n-1)%F==0 and F**2>n


@cache
def N(r,k=2):return net(r,k)[0]


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    base=H.parent/'DualKeyBreakthrough2400/Theory'
    sys.path.insert(0,str(base));from RealAxis import banks,getk
    bb=banks(39,20);loss=(getk(bb,268,101)+15)//16;assert loss==297
    assert P-1==30 and S-1==3228 and gcd(26,P-1)==gcd(26,S-1)==2 and 26%P and 26%S
    # Since the origin bans q=-1 and q=0 at both targets, no Euler return at 25.
    fixed=X**60*D**5*Y**117;budget=B**60*2**(3*loss)
    T=34741;assert fixed*(T-1)**1500<=budget<fixed*T**1500
    assert fixed*(10**11+1)**1375>budget  # even a possible internal Euler row exceeds B
    raw=(base/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,a in json.loads(raw)['small_q_live'].items() if 25 in a];assert len(small)==54
    candidates=small+[q for q in range(1001,T,4) if gcd(q*(q+1),P*S*7*11*19)==1 and gcd((q**26-1)//(q-1),7*11*19)==1 and prime(q)]
    assert len(candidates)==1267 and len(candidates)==len(set(candidates))
    from VerifyOriginCap import verify as verify_cap
    assert verify_cap(base)==(61,[5,29,53])  # Pinned q=17 and independently exhausted q=29.
    candidates=[q for q in candidates if q not in (17,29)]
    d=json.loads((H/'Origin25Factors.json').read_bytes());roots={int(q):r for q,r in d['roots'].items()};assert set(candidates)==roots.keys()
    pc={int(p):tree for p,tree in d['cert'].items()}
    @cache
    def check(p):
        pocklington(p,pc.get(p,[]));return True
    left=[];floor=None
    def charge(q,r,children,siblings):
        assert r in siblings and len(children)==len(set(children)) and not set(children)&{*siblings,q}
        assert (r*r+r+1)%prod(children)==0
        assert all(check(t) and gcd(t,X*D*7*11*19)==1 for t in children)
        return min(N(r)*prod(N(t) for t in children),N(r,4))/N(r)
    for i,q in enumerate(candidates,1):
        if i%200==0:print('checked',i-1,'of',len(candidates),flush=True)
        r=roots[q];assert len(r)==len(set(r));z=(q**26-1)//(q-1)
        assert prime(q) and gcd(q*(q+1),P*S)==gcd(z,P*S)==gcd(q,X*D)==1
        assert z%prod(r)==0 and all(check(p) and gcd(p,q*X*D*7*11*19)==1 for p in r)
        price=prod(N(p) for p in r)
        if q==5:
            # Child groups are mutually disjoint as well as disjoint from roots.
            a=(271,9283,12340172617);b=(37,246187);assert not set(a)&set(b)
            price*=charge(q,305175781,a,r)*charge(q,5227,b,r)
        n=fixed*q**1500*price.numerator**3;den=2**(3*loss)*price.denominator**3
        if n<=B**60*den:left.append(q);continue
        f=(len(str(n//den))-1)//60;floor=f if floor is None else min(floor,f)
    assert sorted(left)==d['residual']
    print('PASS origin exponent 25; candidates',len(candidates),'excluded',len(candidates)-len(left),'residual',sorted(left),'strict floor',floor,flush=True)

if __name__=='__main__':main()
