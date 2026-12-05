"""Exact h70 primary 2/4 secondary projections using h72 and h78 owner facts."""
import argparse,json,sys
from pathlib import Path
from math import gcd,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import BASE,E,HIST,O,R,registry,seed
from Roles import T,S,known,screen
from H72V4Child import FAC as FOUR
from H72V2Child2 import FACTORS as TWO2
from H72V2Child4 import FACTORS as TWO4
from H72V2Child6 import FACTORS as TWO6, LARGE, WITNESSES
from H72V2Child8 import FACTORS as TWO8
from H72V2Child14 import FACTORS as TWO14
from H72V2High import reserve
from H72V2Child10 import FACTORS as TWO10
from H72V2Child12 import FACTORS as TWO12

P=BASE[1]
Q={2:40043070799,4:FOUR[-1]}
F={2:(7,646981,4024507,40043070799),4:FOUR}
# Facts are only hints until exact divisibility and primality have been verified.
K={
 (2,2):TWO2,(2,4):TWO4,(2,6):TWO6,(2,8):tuple(p for p,_ in TWO8)+TWO2,
 (2,10):TWO10,(2,12):TWO12,(2,14):TWO14,
 (4,1):(34499,3834570250630255311991),
 (4,2):(1129,1597,63455983,1639195603,39565995230143,764129755702923013),
 (4,4):(5,6430027599768624444153404299331874080354516331176601749575983767614172164813555586421586749982821490107609521),
 (4,5):(34499,63455983,1639195603),
}


def prepare(a):
    assert __debug__ and a in Q
    paths=(*sorted((HIST/'Packets').glob('*Primes.json')),HIST.parent/'F/H78V4Registry.json')
    reg=registry(paths)
    f=prod(p**e for p,e,_ in WITNESSES)
    assert (LARGE-1)%f==0 and f*f>LARGE
    assert all(reg(p) and pow(w,LARGE-1,LARGE)==1 and gcd(pow(w,(LARGE-1)//p,LARGE)-1,LARGE)==1
               for p,_,w in WITNESSES)
    O.owner_registry=lambda:lambda q:q==LARGE or reg(q)
    root=seed(70); p=Q[a]
    assert a in E.split(root,P)
    rows={**root,P:a};_,_,D=E.state(rows)
    assert O.owner_registry()(p) and D%p==0
    return rows,p,E.split(rows,p)


def run(a, kids, *, brief=False):
    base,q,es=prepare(a)
    kids=kids or es
    assert set(kids)<=set(es) and len(set(kids))==len(kids)
    print(json.dumps(dict(scope=[12,70,P,a],owner=q,spectrum=es)),flush=True)
    for b in kids:
        rows={**base,q:b};X,out,D=E.state(rows)
        hints=(*F[a],*K.get((a,b),()))
        z=reserve(rows,known(rows,D,hints)) if b%2==0 else {'closed':False}
        if z['closed']:
            yield dict(scope=[12,70,P,a,q,b],why='reserve',**z)
            continue
        ranked=sorted((p for p in (P,q) if rows[p]>R.C.valuation(out,p)),key=lambda p:p**(rows[p]-R.C.valuation(out,p)),reverse=True)
        # More than three targets incurs CRT shape explosion; only one of P,Q
        # is included, with P retained for minimal Q heights and high branches.
        add=P if a==2 and (b<=8 or b>=16) else ranked[0]
        z=screen(rows,(T,S,add),hints,layer='first' if brief else 'all')
        yield dict(scope=[12,70,P,a,q,b],**z)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('a',type=int,choices=(2,4));ap.add_argument('kids',type=int,nargs='*');ap.add_argument('--first',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    for z in run(a.a,a.kids,brief=a.first):
        print(json.dumps(z),flush=True)
        if a.check:assert z['closed']
