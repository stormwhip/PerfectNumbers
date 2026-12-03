"""Exact high mandatory-owner cuts in the h72 cell (no search in the replay)."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from H70Even import evaluate

HERE=Path(__file__).resolve().parent

def spectrum():
    initial=seed(72);r=registry();O.owner_registry=lambda:r
    p=BASE[1];assert r(p) and R.C.valuation(E.state(initial)[2],p)==1
    return E.split(initial,p)

def check(v):
    assert v in spectrum()
    reg=registry();p=4737847
    assert reg(p) and R.C.valuation(R.C.sigma(R.SECOND[12],72),p)==1
    O.owner_registry=lambda:reg
    rows={**seed(72),BASE[1]:v}
    X,out,D=E.state(rows)
    from Emitter78 import HINTS
    names=sorted(q for q in set(O.primes(3000))|set(HINTS)|{p} if D%q==0)
    assert all(reg(q) for q in names)
    ext=R.B//(X*D)
    fixed=bool(v%2)
    compelled=[]
    for q in names:
        c=R.C.valuation(D,q)
        def possible(e):
            z=R.C.sigma(q,e)
            return all(R.C.valuation(out,t)+R.C.valuation(z,t)<=a for t,a in rows.items())
        ev=any(possible(e) for e in range(c+c%2,ext.bit_length()+c+1,2) if q**(e-c)<=ext)
        if not ev:
            od=not fixed and q%4==1 and any(possible(e) for e in range(c+(1-c)%4,ext.bit_length()+c+1,4) if q**(e-c)<=ext)
            if not od:return {'height':v,'closed':True,'impossible_owner':q}
            compelled.append(q)
    if compelled:
        return {'height':v,'closed':len(compelled)>1,'compelled_euler':compelled}
    result,_=evaluate(v,extra=(p,),height=72)
    return result

def replay():
    doc=json.loads((HERE/'Packets/H72OwnerHigh.json').read_bytes())
    es=spectrum();assert doc['h']==72 and doc['exact_spectrum']==es and doc['owner']==BASE[1]
    closed=doc['closed'];assert sorted(set(closed))==closed and set(closed)<=set(es)
    for v in closed:
        r=check(v);assert r['closed'];print(json.dumps(r),flush=True)
    return {'h':72,'owner':BASE[1],'closed':closed,'open':sorted(set(es)-set(closed))}

if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--replay',action='store_true')
    cli.add_argument('height',type=int,nargs='*')
    a=cli.parse_args()
    if a.replay:print(json.dumps(replay()),flush=True)
    elif a.height:
        for v in a.height:print(json.dumps(check(v)),flush=True)
    else:print(json.dumps(spectrum()))
