"""Exact ordinary-output prices for all admissible bases at origin Euler exponent 33."""
import json,sys
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyOrigin61 import A,B,C,D,P,S,X,Y,net,prime,value,gcd,prod,sha256,forbidden_lengths,verify29
from VerifyOriginCap import verify as replay_small
from math import lcm


@cache
def cost(r,h=2):
    return net(r,h,set())[0]


def sigma(r,h):
    return (r**(h+1)-1)//(r-1)


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    theory=H.parent/'DualKeyBreakthrough2400/Theory'
    p=theory/'AlphaTail12.json';raw=p.read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e';base=json.loads(raw)
    sys.path.insert(0,str(theory));from RealAxis import banks,getk
    u=(getk(banks(39,20),268,101)+15)//16;assert u==297
    assert replay_small(theory)==(61,[5,29,53]) and 33 in verify29()[1]
    ledger=json.loads((H/'Origin33Factors.json').read_bytes())
    proofs=ledger['pocklington'];used=set()
    @cache
    def certified(n):
        if n<2**64:return prime(n)
        fs=proofs[str(n)];used.add(str(n));assert len(fs)==len({p for p,e,a in fs})
        F=prod(p**e for p,e,a in fs);assert F*F>n and (n-1)%F==0
        for p,e,a in fs:
            assert 1<p<n and e>=1 and 1<a<n and certified(p)
            assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
        return True
    def lhs(q,prem):
        z=sigma(q,33);g=P**value(z,P)*S**value(z,S);assert Y%g==0
        return X**60*D**5*q**1980*(Y//g)**117*prem.numerator**3,(2**(3*u))*prem.denominator**3
    T=145088;ban=7*11*19
    assert X*10**33000>B and X**60*D**5*Y**117*T**(55*33-234)>(B**60<<(3*u))*(P*P*S*S*34)**117
    small=[int(q) for q,aa in base['small_q_live'].items() if 33 in aa]
    large=[]
    for q in range(1001,T,4):
        if not (prime(q) and gcd((q+1)*q,P*S*ban)==1 and gcd(sigma(q,33),ban)==1):continue
        x,y=lhs(q,1)
        if x<=B**60*y:large.append(q)
    cases={int(q):d for q,d in ledger['cases'].items()}
    assert len(small)==54 and len(large)==81 and len(cases)==134 and set(cases)==set(small+large)-{17}
    closed=[];open_=[]
    for q,rec in sorted(cases.items()):
        direct=rec['direct'];assert len(direct)==len(set(direct)) and sigma(q,33)%prod(direct)==0
        assert prime(q) and gcd(q,X*D*ban)==1
        banned={13} if q==29 else set()
        def price(r,h=2):return net(r,max(h,6 if q==29 and r==3 else 2),banned)[0]
        occupied={*direct,q};assert all(certified(r) and gcd(r,X*D*ban*q)==1 for r in direct)
        linked={}
        for r,k,leaves in rec['links']:
            # All smaller even exponents are explicitly impossible. The owner then
            # either emits all named child primes at k or pays the larger exponent.
            assert r in direct and r not in linked and k>=2 and k%2==0
            orders=forbidden_lengths(r)
            if q==29:orders=(*orders,13 if r%13==1 else next(o for o in range(1,13) if pow(r,o,13)==1))
            assert all((q==29 and r==3 and a<6) or any((a+1)%o==0 for o in orders) for a in range(2,k,2))
            assert len(set(leaves))==len(leaves) and not occupied.intersection(leaves)
            assert sigma(r,k)%prod(leaves)==0 and all(certified(p) and gcd(p,X*D*ban)==1 and p not in banned for p in leaves)
            occupied.update(leaves);linked[r]=min(price(r,k)*prod(price(p) for p in leaves),price(r,k+2))
        prem=prod(linked[r] if r in linked else price(r) for r in direct)
        x,y=lhs(q,prem);f=(len(str(x//y))-1)//60
        is_closed=x>B**60*y
        (closed if is_closed else open_).append(q)
        print('PASS' if is_closed else 'OPEN','origin',q,33,'floor',f,flush=True)
    assert used==proofs.keys() and open_==ledger['remaining']
    print('PASS exact origin alpha33 closed',len(closed),'remaining',open_,flush=True)


if __name__=='__main__':main()
