"""Exact scoped support and fixed Euler price on the h6 primary complement."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6Primary import P,AXIS,hints_for,prime,Scope,Axis,Multi,scope,init,sigma,T,S,exponents
from H6FixedEuler import price
from LowF18 import support

PREV={6,9,21,22,24,25,26,28,29,30,32,33,34,36,37,38}
OPEN=sorted(set(AXIS)-PREV)

def run(es,full=False):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6);assert exponents(rows,P,auth=prime)==(1,78,AXIS)
    assert set(es)<=set(OPEN) and len(es)==len(set(es));h0=tuple(Scope.factors(6));out=[]
    for e in es:
        h=hints_for(e);assert all(prime(q) and sigma(P,e)%q==0 for q in h)
        r=rows|{P:e};h=h0+h;key=[18,6,P,e];u=support(r,h,auth=prime)
        if u['closed'] or not full:z=dict(scope=key,closed=u['closed'],support=u)
        elif e%2:z=price(r,h,key,(T,S,P))
        else:
            z=Axis.exact(6,((P,e),),h,banned=u['bans'])
            if not z['closed']:z=Multi.mixed(6,r,h,lim=80,receivers=(T,S,P),banned=u['bans'])
        assert z['scope']==key;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=[18,6],owner=P,strict_naked_tail=78,initial=AXIS,previous_cuts=sorted(PREV),excluded=cut,remaining=sorted(set(OPEN)-set(cut)),closed=False,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,nargs='+');p.add_argument('--price',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.e,a.price),sort_keys=True))
