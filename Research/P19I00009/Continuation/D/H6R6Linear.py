"""Prepaid anonymous-linear checks at low R^6/A contexts, separate from mixed pricing."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Nested import A,P,R,FACT,PART,KEY,Scope,prime,init,scope,sigma,hints_for,support,T,S
from H18Linear import bank
from H20Exterior import windows
from H6SquareRoles import interior,exterior
from LowPacket import child


def context(e,k=None,alternative=False,extra=False):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    f=FACT[e];r=scope(6)|{P:2,R:6,A:e};key=KEY+[A,e];h=set(Scope.factors(6))|set(hints_for(2))|set(f)|set(Scope.O.primes(3000))
    assert sigma(R,6)%A==0 and all(prime(p) and sigma(A,e)%p==0 for p in f)
    if k is not None:
        q=f[-1];r[q]=k;key+=[q,k]
        g=PART.get((e,k),()) if extra else ();assert all(prime(p) and sigma(q,k)%p==0 for p in g);h.update(g)
    else:q=A
    s=support(r,tuple(h),auth=prime);assert not s['closed']
    ts=(T,S,q) if alternative else (T,S,R,q)
    b=bank(r,tuple(h-set(r)),ts,s['bans'])
    return key,b,s


def run(e,k=None,alternative=False,scan=False,extra=False):
    key,b,s=context(e,k,alternative,extra);ir=interior(*b,100000,boxes=True);_,x=windows(*b)
    v=dict(scope=key,targets=b[-3],gaps=b[-2],raw_floor=len(str(int(b[2])))-1,bans=s['bans'],blocks=[(i,len(str(z))) for i,z,_ in b[-1]],inside=dict(closed=ir['closed'],tested=ir['tested'],remaining=ir['remaining_count']),exterior=[(len(u),sum(map(len,u.values()))) for u in x])
    if scan:
        z=child('../E/H1CarrierTail.py','--check');assert z['scope']==[18,1,0] and z['exact_tail_t_return']==8
        Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z)
        v['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,8),split_by_return=True)
    return v

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int);p.add_argument('k',type=int,nargs='?');p.add_argument('--alternative',action='store_true');p.add_argument('--scan',action='store_true');p.add_argument('--check-a12',action='store_true');p.add_argument('--check-nested',action='store_true');p.add_argument('--extra',action='store_true');a=p.parse_args()
    z=run(a.e,a.k,a.alternative,a.scan,a.extra)
    if a.check_a12:
        assert a.e in (10,12) and (a.k,a.alternative,a.scan)==(None,False,False) and z['scope']==KEY+[A,a.e]
        assert z['raw_floor']=={10:2790,12:2850}[a.e] and z['inside']==dict(closed=True,tested=0,remaining=0)
        assert z['exterior']==[(0,0)]*4
    if a.check_nested:
        raw={(4,4):2821,(4,6):2880,(6,2):2815,(8,2):2806}
        assert (a.e,a.k) in raw and not (a.alternative or a.scan or a.extra)
        assert z['scope']==KEY+[A,a.e,FACT[a.e][-1],a.k] and z['raw_floor']==raw[a.e,a.k]
        assert z['inside']==dict(closed=True,tested=0,remaining=0) and z['exterior']==[(0,0)]*4
    print(json.dumps(z,sort_keys=True))
