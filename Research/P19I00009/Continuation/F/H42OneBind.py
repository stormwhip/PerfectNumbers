"""Exact disjoint continuation fragments for h42 L1; no whole prefix claim."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42One import child
from H42OneFour import F,C,M,FAC,check as deep


def q4():
    a=child(4,[4,6,8,10,12,14]);assert a['remaining']==[2]
    p,sp=deep();assert sp['spectrum']==[2,4,6,8] and sp['first_unaffordable']==17
    hints=(*F.HINTS,*FAC);got={}
    for e in sp['spectrum']:
        r={**p,M:e};X,o,D=F.E.state(r);ns=F.known(r,D,hints)
        t=tuple(q for q in (F.T,F.S,M,F.Q,C) if F.V(o,q)<r[q]);f,c=F.bank.fermat,F.bank.cost
        F.bank.fermat,F.bank.cost=F.accepts,F.cost
        try:z=F.screen(r,t,ns,layer='first')
        finally:F.bank.fermat,F.bank.cost=f,c
        assert z['closed'];got[e]=z.get('floor','parity')
        print(json.dumps(dict(scope=[12,42,F.P,1,F.Q,4,C,2,M,e],**z)),flush=True)
    assert got=={2:2455,4:2816,6:3170,8:'parity'}
    return dict(scope=a['scope'],split=a['split'],direct=a['bank'],below_C2=dict(split=sp,closed=got),remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:] in (['q4'],['q8'])
    z=q4() if sys.argv[1]=='q4' else child(8,[2,4,6,8],True)
    assert z['closed'];print(json.dumps(z),flush=True)
