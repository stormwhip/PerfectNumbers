"""Conditional prepaid anonymous Euler at the last R⁶ deep J² row."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Deepest import context,HIGH_OUTPUT,PART,prime,sigma,support,T,S,R
from H6R6Deep import Scope
from H18Linear import bank,windows
from H6SquareRoles import interior


def run():
    pre,H,tail,v,rr,h=context(2);f=HIGH_OUTPUT[2];J=f[-1];x=pre+[H,2,J,2]
    assert sigma(H,2)%J==0 and all(prime(p) for p in f+PART[2]) and all(sigma(J,2)%p==0 for p in PART[2])
    rows=rr|{H:2,J:2};g=set(h+f+PART[2])|set(Scope.O.primes(3000));s=support(rows,g,auth=prime)
    if s['closed']:return dict(scope=x,closed=True,support=s)
    assert s['bans']==[5,7]
    a=bank(rows,tuple(g-set(rows)),(T,S,R,J),s['bans']);_,w=windows(*a);v=interior(*a,50000,boxes=True)
    z=dict(scope=x,raw_floor=len(str(int(a[2])))-1,gaps=a[-2],closed_interior=v['closed'],tested=v['tested'],remaining_interior=v['remaining_count'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
    z['closed']=z['closed_exterior'] and z['closed_interior']
    return z

if __name__=='__main__':
    print(json.dumps(run(),sort_keys=True))
