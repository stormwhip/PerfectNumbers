"""Replay h70 analytic owner-height exclusions and exact complement."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H70 import BASE,E,EXTRA,O,R,V,profiles,registry,seed

HERE=Path(__file__).resolve().parent


def check(a):
    dat,=profiles((a,))
    z=dat['screens']
    if a%2:
        assert z['fixed_euler'] and z['ordinary_or_nonlinear_closed'] and z['generic_linear_closed']
    else:
        assert not z['fixed_euler'] and z['coprime']
        assert z['unnamed_nonlinear_closed'] and z['named_euler_survivors']==0
        assert not z['interior_coordinates'] and z['named_coordinates']==z['free_pairs']==0
        assert not any(z['block_pairs'].values())
    return dat


def run():
    assert __debug__
    r=registry();initial=seed(70);O.owner_registry=lambda:r
    _,_,D=E.state(initial)
    assert all(r(p) and R.C.valuation(D,p)==1 for p in (*BASE,*EXTRA))
    spec=E.split(initial,BASE[1])
    receipt=json.loads((HERE/'Packets/H70Owners.json').read_bytes())
    closed=receipt['closed']
    assert receipt['h']==70 and receipt['owner']==BASE[1] and receipt['exact_spectrum']==spec
    assert closed==sorted(set(closed)) and set(closed)<=set(spec)
    for a in closed:check(a)
    open_=sorted(set(spec)-set(closed))
    return {'status':'OPEN' if open_ else 'PROVED','h':70,'owner':BASE[1],'closed':closed,'open':open_}


if __name__=='__main__':
    print(json.dumps(run()),flush=True)
