"""Exact origin census and certified output prices at Euler exponent 21."""
from pathlib import Path
import json,sys
from functools import cache
from math import gcd,prod
H=Path(__file__).resolve().parent
sys.path[:0]=[str(H),str(H/'SevenDomains')]
from VerifyOrigin25Layer import pocklington,N
from VerifyOrigin61 import B,D,P,S,X,Y,prime,sha256
from ForestCore import certify_ecpp


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    T=254542;a=21;exp=60*a
    theory=H.parent/'DualKeyBreakthrough2400/Theory'
    sys.path.insert(0,str(theory));from RealAxis import banks,getk
    u=(getk(banks(39,20),268,101)+15)//16;assert u==297
    F=X**60*D**5*Y**117;G=B**60*2**(3*u)
    assert P-1==30 and S-1==3228 and gcd(a+1,P-1)==gcd(a+1,S-1)==2 and (a+1)%P and (a+1)%S
    assert F*(T-1)**exp<=G<F*T**exp
    assert F*(10**11+1)**(55*a)>G  # use the internal-safe bound before exterior pricing
    raw=(theory/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,v in json.loads(raw)['small_q_live'].items() if a in v];assert len(small)==49
    from VerifyOriginCap import verify as verify_cap
    assert verify_cap(theory)==(61,[5,29,53]);small=[q for q in small if q not in (17,29)]
    banned=7*11*19
    def sig(q,e):return (q**(e+1)-1)//(q-1)
    candidates=small+[q for q in range(1001,T,4) if gcd(q*(q+1),P*S*banned)==1 and gcd(sig(q,a),banned)==1 and prime(q)]
    assert len(candidates)==len(set(candidates))==6803
    d=json.loads((H/'Origin21Factors.json').read_bytes());roots=d['roots'];pc=d['cert'];ec=d['ecpp']
    assert roots.keys()=={str(q) for q in candidates}
    @cache
    def check(r):
        if str(r) in ec:assert certify_ecpp(r,ec[str(r)])
        else:pocklington(r,pc.get(str(r),[]))
        return True
    worst_num=None;worst_den=None
    bound=B**60
    for i,q in enumerate(candidates,1):
        if i%1000==0:print('checked',i-1,flush=True)
        r=roots[str(q)];assert r and len(r)==len(set(r)) and prime(q) and gcd(q*(q+1),P*S)==gcd(q,X*D)==1
        sg=sig(q,a);assert gcd(sg,P*S)==1 and sg%prod(r)==0 and all(check(p) and gcd(p,q*X*D*banned)==1 for p in r)
        price=prod(N(p) for p in r)
        if q==5:
            owner=12207031;assert owner in r
            # sigma(owner^2) contains a banned prime. Exact h=4 and
            # h=6 independently cover both small heights; h>=8 is owner-only.
            assert gcd(sig(owner,2),banned)>1
            rr=set(r);s=[]
            for h,children in [(4,(131,33899939683211028917156831)),(6,(37871,87368232016235494292855682382769680247))]:
                assert len(children)==len(set(children)) and not set(children)&{*r,q}
                assert sig(owner,h)%prod(children)==0 and all(check(p) and gcd(p,X*D*banned)==1 for p in children)
                s.append(N(owner,h)*prod(N(p) for p in children))
            price*=min(*s,N(owner,8))/N(owner)
        n=F*q**exp*price.numerator**3;den=2**(3*u)*price.denominator**3
        assert n>bound*den,q
        if worst_num is None or n*worst_den<worst_num*den:worst_num,worst_den=n,den
    floor=(len(str(worst_num//worst_den))-1)//60
    print('PASS origin exponent 21; excluded',len(candidates),'exact bases; strict floor',floor,'remaining alpha <=17',flush=True)

if __name__=='__main__':main()
