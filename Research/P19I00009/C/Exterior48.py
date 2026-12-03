"""Exact Euler bound and allocation windows for the exterior-only h=48 cell."""
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Linear import R, T, S, cost, state


def bounds():
    h=48; rows={19:30,T:18,S:h}
    owners=list(map(int,json.loads(Path(__file__).with_name('LinearOwners.json').read_bytes())[str(h)]))
    X,out,D=state(rows); cap=R.B//X
    raw,nl,oc,loss,(g,k)=cost(rows,(T,S),owners,details=True)
    Y=T**g*S**k; top=max([1,*oc.values()]); ext=cap//D
    # If q is exterior, every named owner is ordinary; height at least c rounded up to even.
    for r in oc:
        if R.C.valuation(D,r)%2:ext//=r
    result=[]
    for j in range(g+1):
        for v in range(k+1):
            M=T**j*S**v
            # Separate solo and emitter-joint priced upper bounds on q.
            H=min(ext, int(R.B*M*M/raw), isqrt(int(Fraction(3*R.B*M*Y,2)*top/raw)))
            a=(4+2*M-1)//(2*M)  # the first multiplier producing q>=3
            if a%2==0:a+=1
            b=(H+1)//(2*M)
            if b%2==0:b-=1
            while a<=b and gcd(a,T*S)>1:a+=2
            while a<=b and gcd(b,T*S)>1:b-=2
            if a<=b:result.append((j,v,a,b,2*M*a-1,2*M*b-1))
    qlo=min(t[4] for t in result);qhi=max(t[5] for t in result)
    return dict(pairs=len(result), floor_qlo=len(str(qlo))-1, ceil_qhi=len(str(qhi)),
                qlo=str(qlo),qhi=str(qhi),windows=[[j,v,str(a),str(b)] for j,v,a,b,_,_ in result])

if __name__=='__main__':
    assert __debug__
    z=bounds()
    if '--check' in sys.argv:
        assert (z['pairs'],z['floor_qlo'],z['ceil_qhi'])==(204,349,512)
        assert 10**349<int(z['qlo'])<=int(z['qhi'])<10**512
    if '--windows' not in sys.argv:z.pop('windows')
    print(json.dumps(z,indent=2))
