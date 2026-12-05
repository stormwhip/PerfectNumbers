"""Complete h58 primary exponent 1: compulsory Q and R exact coverage."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import P,Q,initial,check,NOTE,E,O,R,T,S,known,abund,screen,Carrier
from TightBank import cost
from PrimeFilter import accepts

THIRD=114425992166053993
P6=1724843


def third(c):
    rows,hs,q,es=initial(1);assert 2 in es
    fact=NOTE[1,2]
    from math import prod
    reg=O.owner_registry()
    assert prod(fact)==R.C.sigma(q,2) and all(reg(p) for p in fact)
    rows[q]=2;D=E.state(rows)[2]
    assert reg(THIRD) and R.C.valuation(D,THIRD)==1
    spec=E.split(rows,THIRD);assert spec==list(range(2,25,2)) and c in spec
    rows[THIRD]=c;X,out,D=E.state(rows);add=(*hs,*fact)
    sc=[12,58,P,1,q,2,THIRD,c]
    if c==6:
        assert reg(P6) and R.C.sigma(THIRD,c)%P6==0
        add=(*add,P6)
    if abund(rows,D,known(rows,D,add))>2:return dict(scope=sc,closed=True,why='abundance')
    targets=(T,S,THIRD) if c==4 else (T,S,q) if c==6 else (T,S)
    old,ft=Carrier.V.cost,Carrier.V.fermat
    if c==6:Carrier.V.cost,Carrier.V.fermat=cost,accepts
    try:z=screen(rows,targets,add,layer='first')
    finally:Carrier.V.cost,Carrier.V.fermat=old,ft
    return dict(scope=sc,**z)


def verify():
    assert __debug__
    _,_,q,spec=initial(1);assert q==Q[1] and spec==list(range(2,41,2))
    for b in spec[1:]:
        z=check(1,b,'latest' if b in (6,8,10) else 'pair')
        assert z['scope']==[12,58,P,1,q,b] and z['closed'];print(json.dumps(z,sort_keys=True),flush=True)
    es=list(range(2,25,2))
    for c in es:
        z=third(c);assert z['scope']==[12,58,P,1,q,2,THIRD,c] and z['closed']
        if c in (4,6):assert z['why']=='fixed_euler' and z['floor']=={4:2441,6:2428}[c]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58,P,1],closed=True,secondary_owner=q,secondary_exhausted=spec,
                tertiary_owner=THIRD,tertiary_exhausted=es,primary_remaining=[2,4,10],
                whole_closed=False,prior_required='Cut58V6.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
