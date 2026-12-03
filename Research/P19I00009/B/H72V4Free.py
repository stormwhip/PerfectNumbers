"""Exact projection for an exterior Euler prime with a genuinely free emitter."""
from bisect import bisect_left,bisect_right
from itertools import product
from math import gcd,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import E,R
from H72V4Child import run as child
from Linear import divisors,part
from Emitter78 import parity_floor
import ManyTargets as V


def compute(*, carrier=False, state=None):
    rows,targets,names=child(2,authenticated_state=True) if state is None else state
    X,out,D=E.state(rows); cap=R.B//X
    raw,worst,ordinary,_,gaps=V.cost(rows,targets,names,details=True)
    assert raw>R.B*worst and set(ordinary)==set(names)
    D0=D//prod(p**R.C.valuation(D,p) for p in names)
    carriers=[(p,d,z) for p,e in rows.items() for d in divisors(e+1)[1:] if (z:=gcd(part(p,d),D0))>1]
    blocks=[z for _,_,z in carriers]
    assert prod(blocks)==D0 and all(gcd(z,w)==1 for j,z in enumerate(blocks) for w in blocks[j+1:])
    topups=[]
    for p in names:
        c=R.C.valuation(D,p)
        for e in range(c+c%2,cap.bit_length()+1,2):
            uplift=p**(e-c)
            if uplift>cap//D:break
            z=R.C.sigma(p,e)
            if all(R.C.valuation(z,t)+R.C.valuation(out,t)<=h for t,h in rows.items()):
                topups.append(uplift);break
    assert len(topups)==len(names)
    parity=[parity_floor(z) for z in blocks]
    U=R.B//(X*D*prod(topups)*prod(parity))
    if carrier:return targets,gaps,raw,X*D*prod(topups)*prod(parity),tuple(zip(carriers,parity))
    powers=[[p**e for e in range(g+1)] for p,g in zip(targets,gaps)]
    checked=0;survivors=[]
    for js in product(*(range(g+1) for g in gaps)):
        M=prod(ps[j] for ps,j in zip(powers,js))
        # q≡1 mod 4, hence the quotient (q+1)/(2M) is odd; its
        # minimal member is 1 except when M=1 and q>=5.
        q0=2*M-1 if M>1 else 5
        if q0>U or raw*q0>R.B*M*M:continue
        checked+=1
        hlo=2*q0*q0*raw/(3*R.B*M*M)
        lo=hlo.numerator//hlo.denominator+1  # strict N > paired lower bound
        hi=(3*U-1)//(2*q0*q0)
        if lo>hi:continue
        end=gaps[1]-js[1]+1
        for i,w in product(range(gaps[0]-js[0]+1),range(gaps[2]-js[2]+1)):
            A=powers[0][i]*powers[2][w]
            a=bisect_left(powers[1],(lo+A-1)//A,0,end)
            b=bisect_right(powers[1],hi//A,0,end)
            for u in range(a,b):survivors.append((js,(i,u,w)))
    return {'gaps':gaps,'checked_euler_coordinates':checked,'free_open':survivors,'free_role_excluded':not survivors}

if __name__=='__main__':
    assert __debug__
    result=compute()
    assert result['checked_euler_coordinates']==360 and result['free_role_excluded']
    print(json.dumps(result),flush=True)
