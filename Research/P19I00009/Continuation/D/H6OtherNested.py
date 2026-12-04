"""Certified alternate owner axes for currently open h6 primary leaves."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6Primary import P,hints_for,prime,Axis,Multi,Scope,exponents,init,scope,T,S,sigma
from H6Nested import NEXT,Q,more
from H6FixedEuler import price
from LowF18 import support
from H6R6Axis import PART as RP
from H6Primary import EV
EV.update({4135214309206244809097171441:(8019079,191801,49117,),
           16921852117784870513405384531:(235657941517671779,),
           7762618934207534007868519272044696254482577:(39389125521349,267739291,),
           20312093967777791835157:(33189696025780705613,),33189696025780705613:(8297424006445176403,),
           14536854939516493735943110949194727746796380595684819:(200644821434900093581361111149019,),
           200644821434900093581361111149019:(2966092945357145291,),
           })

OWN={1:NEXT[1],4:NEXT[4],8:NEXT[2],14:NEXT[4],20:Q}
AX={1:(135,list(range(2,67,2))),4:(38,list(range(2,19,2))),8:(43,list(range(2,21,2))),14:(28,list(range(2,13,2))),20:(10,[1,2,4])}
P1PART={2:(3,13,17911,8191,11239),4:(4135214309206244809097171441,),6:(15714447286931,16921852117784870513405384531),8:(3,13,199,17911,8191,20719,11239,1058398298911,20312093967777791835157),10:(5171,14628506168849,14536854939516493735943110949194727746796380595684819),12:(131,16433),
        14:(3,13,17911,8191,11239),16:(103,1973,3469),18:(46171,3363419,4457857,69495161),20:(3,13,43,17911,8191,11239)}

def run(e,es,scan):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    q=OWN[e];assert prime(q) and sigma(P,e)%q==0
    r=scope(6)|{P:e};tail,axis=AX[e];assert exponents(r,q,auth=prime)==(1,tail,axis)
    es=es or list(reversed(axis));assert len(es)==len(set(es)) and set(es)<=set(axis)
    h=tuple(Scope.factors(6))+hints_for(e);assert all(prime(p) and sigma(P,e)%p==0 for p in hints_for(e));out=[]
    for k in es:
        if e==8:extra=RP.get(k,())+{2:(3,860337335949350011566923770580707327),4:(11,31,41)}.get(k,())
        elif e==1:extra=P1PART.get(k,())
        elif e in (4,14):extra={2:(7,127,7762618934207534007868519272044696254482577),4:(5,38281,96931)}.get(k,())
        else:extra=more(q,k)
        assert all(prime(p) and sigma(q,k)%p==0 for p in extra)
        hh=h+extra;rr=r|{q:k};key=[18,6,P,e,q,k];s=support(rr,hh,auth=prime)
        if not scan or s['closed']:z=dict(scope=key,closed=s['closed'],support=s)
        elif e%2 or k%2:z=price(rr,hh,key,(T,S,P,q))
        else:
            z=Axis.exact(6,((P,e),(q,k)),hh,banned=s['bans'])
            if not z['closed']:z=Multi.mixed(6,rr,hh,lim=80,receivers=(T,S,q),banned=s['bans'])
        assert z['scope']==key;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=[18,6,P,e],owner=q,strict_naked_tail=tail,initial=axis,excluded=cut,remaining=sorted(set(axis)-set(cut)),closed=set(cut)==set(axis),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=OWN);p.add_argument('k',type=int,nargs='*');p.add_argument('--price',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.e,a.k,a.price),sort_keys=True))
