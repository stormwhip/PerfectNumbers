"""Exact Q axis on h6 P²/R^4; never counts a projection as the whole R axis."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6RSupport import P,R,prime,Scope,init,scope,sigma,hints_for,exponents
from H6P2R2 import Axis,Multi,T,S
from LowF18 import support

Q=2664671859435899777009178352875973941796840194058091
F=(11,31,41,178812583872221191,Q)
KEY=[18,6,P,2,R,4]
# Naked affordability allows 2..14 even. Recomputing σ(Q^e) and
# the fixed-row ledger already removes 8,10,12,14 before pricing.
AXIS=[2,4,6]
PART={2:(7,1123),4:(5,11,31,211,1151),6:(43,2087,7841)}

def run(es,scan):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:4};assert sigma(P,2)%R==0 and sigma(R,4)==prod(F) and all(prime(p) for p in (*rows,*F))
    c,tail,v=exponents(rows,Q,auth=prime);assert (c,tail,v)==(1,16,AXIS)
    h=tuple(Scope.factors(6))+hints_for(2)+F
    assert len(es)==len(set(es)) and set(es)<=set(v)
    out=[]
    for e in es:
        f=PART[e];assert all(prime(p) and sigma(Q,e)%p==0 for p in f)
        r=rows|{Q:e};s=support(r,h+f,auth=prime);k=KEY+[Q,e]
        if s['closed'] or not scan:z=dict(scope=k,closed=s['closed'],support=s)
        else:
            b=s['bans'];a=Axis.exact(6,((P,2),(R,4),(Q,e)),h+f,banned=b)
            if not a['closed']:a=Multi.mixed(6,r,h+f,lim=80,receivers=(T,S,Q),banned=b)
            assert a['scope']==k;z=dict(scope=k,closed=a['closed'],price=a)
        out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);remain=sorted(set(v)-set(cut))
    return dict(scope=KEY,owner=Q,initial=v,tail=tail,cut=cut,remaining=remain,closed=not remain,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',nargs='*',type=int);p.add_argument('--price',action='store_true');p.add_argument('--check-high',action='store_true');a=p.parse_args()
    if a.check_high:assert not a.e and not a.price
    z=run([6,4] if a.check_high else a.e,a.price or a.check_high)
    if a.check_high:
        assert z['cut']==[4,6] and z['remaining']==[2] and not z['closed']
        assert json.loads(json.dumps(z))==json.loads((HERE/'H6R4AxisReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
