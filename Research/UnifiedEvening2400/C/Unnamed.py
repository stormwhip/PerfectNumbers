"""Fourth prefix: remove all named prime suppliers and force new ordinary pivots."""
from math import gcd,prod,isqrt
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SquarePairs import P
BASE=Path(__file__).parent

def run():
    H=(222,18,22,6);HC=(222,17,21,5);B=10**2400
    named=[2677,139,29,127,130817,1254751,150670087]
    ns=[];X=prod(p**h for p,h in zip(P,H)); bound=prod(p**e for p,e in zip(P,HC));opt={}
    for p,h in zip(P,H):
        n=(p**(h+1)-1)//(p-1)
        for q in P:
            while n%q==0:n//=q
        ns.append(n)
    L=X*prod(ns); assert len(set(named))==len(named)
    for z in named:
        assert z>2 and all(z%d for d in range(2,isqrt(z)+1)); assert L%z==0 and L%(z*z)!=0
        d={}
        for p in P:
            d[p]=next((i for i in range(1,5101) if (p-1)%i==0 and pow(z,i,p)==1),None)
        opts={False:1,True:1}; h=1
        while L*z**(h-1)<=B:
            assert h+1<=5100
            eu=h%2==1
            if not eu or (h%4==1 and z%4==1):
                J=1
                for p in P:
                    if d[p] and (h+1)%d[p]==0:
                        nn=pow(z,h+1,p**10)-1; vv=0
                        assert nn # otherwise use larger bound
                        while nn%p==0:nn//=p;vv+=1
                        den=z-1
                        while den%p==0:den//=p;vv-=1
                        J*=p**vv
                opts[eu]=max(opts[eu],J)
            h+=1
        opt[z]=[opts[False],opts[True]]
    F=prod(o[0] for o in opt.values());F=max([F]+[F//a*b for a,b in opt.values()]);U=json.loads((BASE/'Fourth.json').read_text())['J_upper']
    # Ordinary parity imposes an extra unconditional charge on named ordinary primes.
    # L bound and J_I use the original unrounded L; reimburse with unknown external
    # rows only when disjoint from named internal factors (which all are).
    F0=prod(named)//max([1]+[z for z in named if z%4==1]); lb=(bound*L*F0+2*B-1)//(2*B)
    assert lb>F*U;return dict(named=opt,one_Euler_product=F,uniform_parity_size_multiplier=F0,required_internal=lb,unnamed_count_at_least=2)
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
