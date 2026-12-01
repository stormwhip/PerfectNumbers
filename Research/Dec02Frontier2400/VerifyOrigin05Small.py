"""Exactly exclude the eight pinned Euler bases below 1001 at origin alpha=5."""
from pathlib import Path
import sys,json
from math import gcd,prod
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from VerifyOrigin25Layer import N,pocklington
from VerifyOrigin61 import B,X,D,P,S,Y,prime,sha256


def sig(q,e):return (q**(e+1)-1)//(q-1)


def main():
    if not __debug__:raise SystemExit('Assertions must be enabled')
    t=H.parent/'DualKeyBreakthrough2400/Theory';sys.path.insert(0,str(t));from RealAxis import banks,getk
    u=(getk(banks(39,20),268,101)+15)//16;assert u==297
    raw=(t/'AlphaTail12.json').read_bytes().replace(b'\r\n',b'\n');assert sha256(raw).hexdigest()=='6ee4bac235bc835226b06ad5241792c232802216b384a3f25a567ce31f27e20e'
    small=[int(q) for q,v in json.loads(raw)['small_q_live'].items() if 5 in v];assert small==[29,281,337,421,617,701,757,953]
    d=json.loads((H/'Origin05SmallFactors.json').read_bytes());trees=d['trees'];pc=d['cert'];assert trees.keys()=={str(q) for q in small}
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
    F=X**40*D**5*Y**78;G=B**40*2**(2*u)
    for q in small:
        T=trees[str(q)];z=sig(q,5);assert prime(q) and q%4==1 and z%prod(c[0] for c in T)==0
        assert gcd(q,X*D)==1 and gcd(z,ban*P*S)==1
        seen=set();w=prod(walk(q,c,seen) for c in T)
        n=F*q**200*w.numerator**2;dd=2**(2*u)*w.denominator**2
        assert n>G*w.denominator**2
        print(q,'owners',len(seen),'floor',(len(str(n//dd))-1)//40,flush=True)
    print('PASS all eight pinned origin bases at alpha=5; q>1000 not covered',flush=True)

if __name__=='__main__':main()
