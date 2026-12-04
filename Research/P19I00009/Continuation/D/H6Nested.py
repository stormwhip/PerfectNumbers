"""Split selected low h6 leaves using their independently certified output owner."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H6Primary import P,hints_for,prime,Axis,Multi,Scope,exponents,init,scope,T,S,sigma

NEXT={1:8019079,2:1606552833817814419,4:83072066499579133396151,5:1606552833817814419,6:4051399901325325820640551937927989723302982337546761}
Q=NEXT[6]
QPART={2:(1207727,913756646297765269,18541317830942023710059413),3:(449299,992521),5:(8161,62351,67141),6:(3442063,5078893),7:(40153,680611),9:(8124931,)}
NESTED_CUT=(4,5,6,8)
P2_CUT=(18,20,22,24)

def more(p,k):
    v=tuple(q for d,ps in QPART.items() if p==Q and (k+1)%d==0 for q in ps)
    assert all(prime(q) and sigma(p,k)%q==0 for q in v)
    return v

def run(e,selected=(),*,verify=False):
    init(); Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:e};p=NEXT[e]; h=hints_for(e)
    assert prime(p) and sigma(P,e)%p==0 and all(prime(q) and sigma(P,e)%q==0 for q in h)
    c,tail,axis=exponents(rows,p,auth=prime)
    if e==6:assert (c,tail,axis)==(1,17,[1,2,4,5,6,8])
    if e==2:assert (c,tail,axis)==(1,51,list(range(2,25,2)))
    assert len(set(selected))==len(selected) and set(selected)<=set(axis)
    cut=[]
    for k in selected or axis:
        hints=h if verify else h+more(p,k)
        z=Axis.exact(6,((P,e),(p,k)),hints)
        if not z['closed']:z=Multi.mixed(6,rows|{p:k},hints,lim=100,receivers=(T,S,p),windows=not verify)
        assert z['scope']==[18,6,P,e,p,k]
        if z['closed']:cut.append(k)
        if not verify:print(json.dumps(z),file=sys.stderr,flush=True)
    remain=sorted(set(axis)-set(cut))
    return dict(scope=[18,6,P,e],owner=p,axis=axis,incoming=c,tail=tail,closed=not remain,cuts=cut,remaining=remain)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('e',type=int,choices=NEXT);ap.add_argument('k',type=int,nargs='*');ap.add_argument('--check-high',action='store_true');ap.add_argument('--check-p2',action='store_true');a=ap.parse_args()
    if a.check_high:assert a.e==6 and not a.k
    if a.check_p2:assert a.e==2 and not a.k
    z=run(a.e,NESTED_CUT if a.check_high else P2_CUT if a.check_p2 else a.k,verify=a.check_high or a.check_p2)
    if a.check_high:assert z['cuts']==list(NESTED_CUT)
    if a.check_p2:assert z==json.loads(Path(__file__).with_name('H6P2Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
