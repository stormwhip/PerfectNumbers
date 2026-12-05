"""Replay independent exact pricing of high surviving R exponents at P²."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6RSupport import PART,P,R,Scope,prime,init,scope,sigma,hints_for,exponents
from H6P2R2 import Axis,Multi,T,S


def run(es):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2};assert prime(R) and sigma(P,2)%R==0
    n,tail,x=exponents(rows,R,auth=prime);assert (n,tail,x)==(1,51,list(range(2,25,2)))
    assert len(es)==len(set(es)) and set(es)<=(set(PART)&set(x))
    key=[18,6,P,2];h=tuple(Scope.factors(6))+hints_for(2);z=[]
    for e in es:
        f=PART[e];assert all(prime(q) and sigma(R,e)%q==0 for q in f)
        a=Axis.exact(6,((P,2),(R,e)),h+f)
        if not a['closed']:a=Multi.mixed(6,rows|{R:e},h+f,lim=60,receivers=(T,S,R))
        assert a['scope']==key+[R,e]
        z.append(a);print(json.dumps(a,sort_keys=True),file=sys.stderr,flush=True)
    return dict(scope=key,owner=R,checked=es,cuts=[a['scope'][-1] for a in z if a['closed']],results=z)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',nargs='+',type=int);p.add_argument('--check',action='store_true');a=p.parse_args()
    z=run(a.e)
    if a.check:
        assert a.e==z['cuts']
        assert json.loads(json.dumps(z))==json.loads((HERE/'H6RPriceReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
