"""Standard library exact anchor and compulsory-axis arithmetic at f2:g18:h28."""
from functools import cache
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round6'))
from LowTwo import B,BASE,C,child_domain,derive,inventory

P=4272842480606632570224757
Q=58395133
AXES=(2551,2801,4637,229)


def anchor():
    assert __debug__
    _,second,_=inventory()
    scope=second['18']; assert scope[-1]==(P,18)
    assert C.pc.prime64(Q) and C.sigma(P,18)%Q==0
    third,tail=child_domain(scope,BASE,Q)
    assert tail==189 and len(third)==67
    rr=third['28']; bad,observation=derive(rr,BASE)
    assert bad==BASE and observation['reason'] is None
    assert all(C.pc.prime64(p) for p in AXES)
    st=C.State(rr); assert all(st.D%p==0 for p in AXES)
    R=C.sigma(Q,28)
    assert len(str(R))==218 and pow(2,R-1,R)!=1
    return tuple(rr),R


@cache
def row(q,h):
    return q**h,C.sigma(q,h)


def state(rows):
    vals=[row(q,h) for q,h in rows]; n=sum(h%2 for _,h in rows)
    if n>1 or any(h%2 and (q%4!=1 or h%4!=1) for q,h in rows):return None
    pool=prod(q for q,_ in rows); X=prod(x for x,_ in vals); raw=prod(s for _,s in vals)
    if gcd(raw*pool,19)!=1 or raw>2*X:return None
    assert raw%2**n==0
    D=raw//2**n
    if any(D%(q*x)==0 for (q,_),(x,_) in zip(rows,vals)):return None
    while (g:=gcd(D,pool))>1:D//=g
    return (X,D,n) if X*D<=B else None


def join(rows,exact,axes,limit,steps):
    if not axes:return True
    X,D,n=exact
    q,*rest=axes
    r=D; v=0
    while r%q==0:r//=q;v+=1
    assert v>=1 and all(D%p==0 for p in rest)
    pressure=X*D*prod(p for p in rest if (n or p%4==3) and D%(p*p))
    h=v
    while pressure<=B:
        if h%2==0 or (not n and q%4==h%4==1):
            steps[0]+=1
            if steps[0]>limit:return None
            rr=rows+((q,h),); nxt=state(rr)
            if nxt is not None:
                answer=join(rr,nxt,rest,limit,steps)
                if answer is not False:return answer
        pressure*=q;h+=1
    return False


def split_proof(axis, add=None, limit=4000):
    rr,_=anchor(); st=C.State(rr)
    assert axis not in dict(rr) and axis not in BASE and C.pc.prime64(axis) and st.D%axis==0
    other=tuple(p for p in AXES if p!=axis)
    ds,tail=child_domain(list(rr),BASE,axis)
    excluded=[]; unfinished=[]
    for h,r in ds.items():
        steps=[0]; ex=state(tuple(r)); assert ex is not None
        aux=() if add is None else add.get(int(h),())
        assert all(C.pc.prime64(p) and ex[1]%p==0 and p not in other for p in aux)
        result=join(tuple(r),ex,aux+other,limit,steps)
        if result is False:excluded.append(int(h))
        if result is None:unfinished.append(int(h))
    return {'axis':axis,'domain':list(map(int,ds)),'bare_tail':tail,'excluded':excluded,'budget_open':unfinished}


if __name__=='__main__':
    print(json.dumps({str(p):split_proof(p) for p in AXES},indent=2))
