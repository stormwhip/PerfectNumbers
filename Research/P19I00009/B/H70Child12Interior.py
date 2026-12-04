"""Modulus-squared interior Euler screen for h70 primary 12 / secondary 12."""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import gcd,lcm
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from Emitter78 import HINTS
from H70 import EXTRA
from H70Lower import SPLIT
from H72V2Child2Phi13Lift import match_count
from H72V4Free import compute as base
from Linear import crt


def authenticated_state():
    assert __debug__
    reg=registry();O.owner_registry=lambda:reg
    P=BASE[1];Q=SPLIT[12];parent=seed(70)
    assert 12 in E.split(parent,P)
    primary={**parent,P:12};assert 12 in E.split(primary,Q)
    rows={**primary,Q:12};_,_,D=E.state(rows)
    owners=tuple(sorted(p for p in set(O.primes(3000))|set(HINTS)|set(EXTRA) if D%p==0))
    assert all(reg(p) for p in owners)
    return rows,(R.T,R.SECOND[12],P),owners,D,reg,Q


def run():
    rows,ts,owners,D,reg,Q=authenticated_state()
    P=BASE[1]
    _,gaps,raw,F,blocks=base(carrier=True,state=(rows,ts,owners))
    pw=[[p**i for i in range(g+1)] for p,g in zip(ts,gaps)]
    stats=[];remain=[]
    for idx,((p,d,Z),f) in enumerate(blocks):
        assert reg(d) and F%f==0
        ct=Counter();stats.append(dict(source=p,index=d,counts=ct))
        if F//f>R.B:ct['mass_cut']=1;continue
        A=lcm(4,d)
        for ids in product(*(range(g+1) for g in gaps)):
            M=1
            for powers,i in zip(pw,ids):M*=powers[i]
            lower=max(5,2*M-1);upper=int(R.B*M*M/raw)
            if lower>upper:continue
            ct['price_coordinates']+=1
            if d%4==1 and Z%d==0 and D%(d*d)!=0 and (d+1)%M==0 and lower<=d<=upper:
                remain.append((idx,ids,d,d,1,1,1));ct['ramified']+=1
            m=lcm(M,A);qr=crt(-1,M,1,A);cr=crt(-Z,M,Z,A)
            if qr is None or cr is None:continue
            l=qr+((lower-qr+m-1)//m)*m
            # First restrict the quotient by the actual progression endpoints.
            u=qr+((upper-qr)//m)*m
            if l>u:continue
            if l>Z:continue
            for _ in range(4):
                cl=cr+(((Z+u-1)//u-cr+m-1)//m)*m
                U=Z//l;ch=cr+((U-cr)//m)*m
                if cl>ch:break
                assert cl>0
                l=max(l,qr+(((Z+ch-1)//ch-qr+m-1)//m)*m)
                u=min(u,qr+(Z//cl-qr)//m*m)
                if l>u:break
            else:
                assert gcd(l,m)==1
                ct['reciprocal_windows']+=1
                matches=match_count(Z,l,u,cl,ch,m)
                if matches==0:ct['squared_cuts']+=1;continue
                remain.append((idx,ids,l,u,cl,ch,m,matches))
    return dict(scope=[12,70,P,12,Q,12],gaps=gaps,roles_excluded='named/nonlinear',stats=stats,
                interior_closed=not remain,windows=len(remain),
                windows_sha256=sha256(json.dumps(remain,separators=(',',':')).encode()).hexdigest(),rows=remain)

if __name__=='__main__':
    z=run()
    if '--windows' not in sys.argv:z.pop('rows')
    print(json.dumps(z),flush=True)
