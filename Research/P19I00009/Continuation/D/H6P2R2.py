"""Bounded exact third compulsory axis at h6 primary P², secondary R²."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H6Nested import NEXT,P,hints_for,prime,Axis,Multi,Scope,exponents,init,scope,T,S,sigma

R=NEXT[2]
W=860337335949350011566923770580707327

def run(check_heights=()):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:2}
    assert sigma(R,2)==3*W and prime(W) and all(prime(p) for p in rows)
    X,y,D=Axis.state(rows);assert D%W==0
    c,tail,axis=exponents(rows,W,auth=prime)
    assert (c,tail,axis)==(1,25,[2,4,6,8,10,12])
    print(json.dumps(dict(scope=[18,6,P,2,R,2],owner=W,tail=tail,axis=axis)),flush=True)
    assert set(check_heights)<=set(axis) and len(set(check_heights))==len(check_heights)
    cut=[]
    for e in check_heights:
        z=Axis.exact(6,((P,2),(R,2),(W,e)),hints_for(2))
        if not z['closed']:z=Multi.mixed(6,rows|{W:e},hints_for(2),lim=100,receivers=(T,S,W))
        assert z['scope']==[18,6,P,2,R,2,W,e]
        if z['closed']:cut.append(e)
        print(json.dumps(z,sort_keys=True),flush=True)
    left=sorted(set(axis)-set(cut))
    return dict(scope=[18,6,P,2,R,2],owner=W,incoming=c,tail=tail,axis=axis,cuts=cut,remaining=left,closed=not left)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('e',type=int,nargs='*');ap.add_argument('--check-high',action='store_true');a=ap.parse_args()
    if a.check_high:assert not a.e
    o=run((8,10,12) if a.check_high else a.e)
    if a.check_high:assert o==json.loads(Path(__file__).with_name('H6P2R2Receipt.json').read_bytes())
    print(json.dumps(o,sort_keys=True))
