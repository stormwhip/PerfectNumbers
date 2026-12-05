"""Explore only exact W=4,6 at h6 P²/R²; unclosed roles remain explicit."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2R2 import P,R,W,Axis,Multi,Scope,init,scope,prime,hints_for,sigma,T,S
from LowF18 import support

PART={4:(),6:(97651,14288023,25405687903)}

def run(e,price=False):
    init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:2,W:e}
    assert sigma(P,2)%R==0 and sigma(R,2)==3*W and all(prime(q) for q in rows)
    f=PART[e];assert all(prime(q) and sigma(W,e)%q==0 for q in f)
    h=tuple(Scope.factors(6))+hints_for(2)+f
    z=support(rows,h,auth=prime);key=[18,6,P,2,R,2,W,e]
    if z['closed'] or not price:return dict(scope=key,closed=z['closed'],support=z)
    b=z['bans']; assert set(b).isdisjoint(rows)
    q=Axis.exact(6,((P,2),(R,2),(W,e)),h,banned=b)
    if not q['closed']:q=Multi.mixed(6,rows,h,lim=100,receivers=(T,S,W),banned=b)
    assert q['scope']==key
    return dict(scope=key,closed=q['closed'],support=z,price=q)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=(4,6));p.add_argument('--price',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    z=run(a.e,a.price)
    if a.check:
        name='H6W6Receipt.json' if a.e==6 else 'H6W4OtherReceipt.json'
        assert (a.e==6 and not a.price and z['closed'] and z['support']['closed']) or (a.e==4 and a.price and not z['closed'])
        assert json.loads(json.dumps(z))==json.loads((HERE/name).read_bytes())
    print(json.dumps(z,sort_keys=True))
