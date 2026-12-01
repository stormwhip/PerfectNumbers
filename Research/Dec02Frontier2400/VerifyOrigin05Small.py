"""Exactly exclude the eight pinned Euler bases below 1001 at origin alpha=5."""
from pathlib import Path
import sys,json
from math import gcd,prod
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import N,pocklington
from VerifyOrigin61 import B,X,D,P,S,Y,prime,sha256,value


def sig(q,e):return e+1 if q==1 else (q**(e+1)-1)//(q-1)


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    t=H.parent/'DualKeyBreakthrough2400/Theory';sys.path.insert(0,str(t));from RealAxis import banks,getk
    u=(getk(banks(39,20),268,101)+15)//16;assert u==297
    raw=(t/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,v in json.loads(raw)['small_q_live'].items() if 5 in v];assert small==[29,281,337,421,617,701,757,953]
    # The stronger ordinary bank can be used without an explicit root charge
    # to exclude the zero-return high tail. Its rebated ordinary rows are not
    # charged by this separate bound.
    sys.path.insert(0,str(t));from ReserveGrid import improved
    rebated=(138902479,104638903,14716545665249,325315045204823183)
    assert all(q%4!=1 or gcd(sig(q,5),P*S)>1 for q in rebated)
    loss=(getk(improved(),268,101)+15)//16;assert loss==237
    fixed=X**40*D**5*Y**78;z=B**40*2**(2*loss)
    assert fixed*10**1680*(10**11+1)**175>z
    assert fixed*10**1680*(10**8+1)**200>z
    mode='near' if sys.argv[1:]==['--near'] else 'small';assert not sys.argv[1:] or mode=='near'
    if mode=='near':
        assert [r for r in range(1,7) if sig(r,5)%7]==[1]
        qs=[q for q in range(1009,10**7,84) if gcd(q*(q+1),7*11*19*P*S)==1 and gcd(sig(q,5),7*11*19)==1 and prime(q)]
        assert len(qs)==17301
    else:qs=small
    d=json.loads((H/('Origin05NearFactors.json' if mode=='near' else 'Origin05SmallFactors.json')).read_bytes());trees=d['trees'];pc=d['cert'];assert trees.keys()=={str(q) for q in qs}
    ban=7*11*19
    @cache
    def check(r):pocklington(r,pc.get(str(r),[]));return True
    def walk(q,node,seen):
        r,tail,by=node;assert r not in seen and check(r) and gcd(r,X*D*q*ban)==1
        seen.add(r);assert tail>=2 and tail%2==0
        legal={h for h in range(2,tail,2) if gcd(sig(r,h),ban)==1}
        assert legal=={h for h,T in by} and len(legal)==len(by)
        w=[N(r,tail)]
        for h,T in by:
            assert T and sig(r,h)%prod(c[0] for c in T)==0
            w.append(N(r,h)*prod(walk(q,c,seen) for c in T))
        return min(w)
    G=B**40*2**(2*u);left=[];least_n=least_d=None
    @cache
    def F(i,j):
        m=P**i*S**j;assert Y%m==0
        return X**40*D**5*(Y//m)**78
    for a,q in enumerate(qs,1):
        if mode=='near' and a%2000==0:print('checked',a-1,flush=True)
        T=trees[str(q)];z=sig(q,5);assert prime(q) and q%4==1 and z%prod(c[0] for c in T)==0
        assert q<10**7<10**11+1 and gcd(q,X*D)==1 and gcd(q+1,P*S)==1 and gcd(z,ban)==1
        i,j=value(z,P),value(z,S)
        if mode=='small':assert not (i or j)
        seen=set();w=prod(walk(q,c,seen) for c in T)
        n=F(i,j)*q**200*w.numerator**2;dd=2**(2*u)*w.denominator**2
        if n<=G*w.denominator**2:left.append(q);continue
        if least_n is None or n*least_d<least_n*dd:least_n,least_d=n,dd
        if mode=='small':print(q,'owners',len(seen),'floor',(len(str(n//dd))-1)//40,flush=True)
    assert left==d.get('residual',[])
    print('PASS origin alpha=5',mode,'exact census',len(qs),'closed',len(qs)-len(left),'residual',left,'floor',(len(str(least_n//least_d))-1)//40,flush=True)

if __name__=='__main__':main()
