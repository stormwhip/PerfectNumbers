"""Cold replay of the second h58 owner-height cut, without rerunning Cut58."""
import argparse,json,sys
from math import gcd
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut58 import REMAIN
from Mid import P,build,verify
from Scope import BASE,E,O,R


def check():
    assert __debug__
    closed=[]
    for a,f,n in ((22,3009,3532),(24,3095,2116)):
        assert a in REMAIN
        z=verify(58,a,target='primary')
        assert z['scope']==[12,58,P,a] and z['closed'] and z['nonlin_floor']==f
        assert z['price_coordinates']==n and z['interior']==z['exterior']==0
        closed.append(a);print(json.dumps(z,sort_keys=True),flush=True)
    a=36
    r,_,spectrum=build(58,a)
    assert a in REMAIN and set(REMAIN)<=set(spectrum)
    q=BASE[0];X,out,D=E.state(r);c=R.C.valuation(D,q)
    assert O.owner_registry()(q) and c==1
    assert X*D<=R.B<X*D*q
    # The compulsory owner can afford only exponent 1 under the old demand.
    # The new demand from sigma(q)=q+1 then overflows the absolute size bound.
    assert q%4==1 and all(e%2==0 for e in r.values())
    y=X*q; emitted=out*(q+1)
    assert emitted%4==2
    odd=emitted//2; demand=odd//gcd(odd,y)
    size=y*demand; assert size>R.B and len(str(size))-1==2404
    assert not E.split(r,q)
    print(json.dumps(dict(scope=[12,58,P,a],owner=q,affordable=[1],mass_floor=2404,exact_children=[],closed=True)),flush=True)
    closed.append(a)
    residual=sorted(set(REMAIN)-set(closed)); assert residual==[1,2,4,5,6,8,9,10,12,13,14,16,18,20]
    return dict(scope=[12,58],status='OPEN',whole_closed=False,owner=P,closed_heights=closed,
                prior_required='Cut58.py --check',remaining=residual)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True)
    p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
