"""Exact h72 v4 short mandatory-owner split, one bounded-price child."""
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from Emitter78 import HINTS
from H72 import spectrum
from Linear import cost

HERE=Path(__file__).resolve().parent
P=BASE[1]
FAC=(11,181,241,1151,405041871821,2381199103376877204150795161)
Q=FAC[-1]

def run(child=10, *, authenticated_state=False):
    assert __debug__ and child in (1,2,4,5,6,8,9,10) and 4 in spectrum()
    files=(HERE/'Packets/H72V4Primes.json',)
    if child in (1,4):files=(*files,HERE/f'Packets/H72V4Child{child}Primes.json')
    reg=registry(files);O.owner_registry=lambda:reg
    assert len(set(FAC))==len(FAC) and all(reg(p) for p in FAC)
    assert prod(FAC)==R.C.sigma(P,4)
    parent={**seed(72),P:4};_,_,D=E.state(parent)
    assert reg(Q) and R.C.valuation(D,Q)==1
    heights=E.split(parent,Q);assert heights==[1,2,4,5,6,8,9,10]
    rows={**parent,Q:child};X,out,D=E.state(rows)
    targets=(R.T,R.SECOND[12],P)
    gaps=[rows[p]-R.C.valuation(out,p) for p in targets]
    assert all(g>0 for g in gaps) and min(targets)>(R.B//X).bit_length()+1
    cached=(34499,63455983,1639195603) if child==5 else ()
    if child==4:
        big=6430027599768624444153404299331874080354516331176601749575983767614172164813555586421586749982821490107609521
        assert reg(5) and 5*big==R.C.sigma(Q,4)
        cached=(big,)
    if child==1:
        cached=(34499,3834570250630255311991)
        assert 2*3**2*prod(cached)==R.C.sigma(Q,1) and reg(3)
    if child==2:
        cached=(1129,1597,63455983,1639195603,39565995230143,764129755702923013)
        assert len(set(cached))==len(cached) and prod(cached)==R.C.sigma(Q,2)
    assert all(reg(p) and D%p==0 for p in cached)
    owners=sorted(p for p in set(O.primes(3000))|set(HINTS)|set(FAC)|set(cached)|{4737847} if D%p==0)
    assert all(reg(p) for p in owners)
    if authenticated_state:return rows,targets,owners
    z=cost(rows,targets,owners)
    closed=z is not None and min(z)>R.B
    if child%2:assert Q%4==child%4==1
    return dict(scope=[72,P,4],owner=Q,child=child,gaps=gaps,spectrum=heights,
                owners=owners,floors=None if z is None else [len(str(int(s)))-1 for s in z],proved=closed,
                open=[a for a in heights if not closed or a!=child])

if __name__=='__main__':
    args=[int(a) for a in sys.argv[1:] if a!='--check']
    assert len(args)<=1
    z=run(*args);print(json.dumps(z),flush=True)
    if '--check' in sys.argv:assert z['proved']
    if z['child']==2:assert not z['proved'] and z['floors']==[2777,2367]
