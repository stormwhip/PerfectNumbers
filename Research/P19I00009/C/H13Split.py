"""Two exact owner heights for f18.h13: authenticate and reprice distinct forced rows."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from H13Owners import run as parent, FACTORS, FIX, O,R,T,S,state,losses

Q=108968620845142283
HINTS={2:(11874160328892377387553019359594373,),
       4:(11,141263587823290041931,90736683161420813924354251647338115336239502641)}


def run():
    assert __debug__
    old=parent()
    assert old==json.loads((C/'H13OwnersReceipt.json').read_bytes())
    assert old['heights'][str(Q)]==[2,4] and set(HINTS)==set(old['heights'][str(Q)])
    primal=R.load_registry(C/'H13OwnerRegistry.json')
    prior=O.owner_registry(); out=[]
    for e,children in HINTS.items():
        assert prod(children)==R.C.sigma(Q,e) and all(primal(r) for r in children)
        fixed={**FIX,Q:e}; X,Z,D=state(fixed)
        owners=sorted((set(FACTORS)|set(children))-fixed.keys())
        assert all(D%r==0 and (prior(r) or primal(r)) for r in owners)
        g=18-R.C.valuation(Z,T);k=13-R.C.valuation(Z,S)
        c=R.B//X
        assert min(T,S)>c.bit_length()+1
        lower={}
        for r in owners:
            v=R.C.valuation(D,r);cand=[]
            for a in range(v+v%2,v+(R.B//(X*D)).bit_length()+1,2):
                W=r**a
                if X*(D//r**v)*W>R.B:break
                z=R.C.sigma(r,a)
                if z%3==0 or any(R.C.valuation(z,s)+R.C.valuation(Z,s)>h for s,h in fixed.items()):continue
                M=T**R.C.valuation(z,T)*S**R.C.valuation(z,S)
                cand.append(Fraction(W,M*M))
            if not cand:break
            lower[r]=min(cand)
        if len(lower)!=len(owners):out.append([e,'no ordinary height',True]);continue
        loss=losses(T,S,g,k,c,tuple(sorted(set(fixed)|set(owners)|{3})),True)[0]
        lb=Fraction(X*T**(2*g)*S**(2*k),loss)*prod(lower.values())
        out.append([e,len(str(int(lb)))-1,lb>R.B])
    return dict(cell=[18,13],split=str(Q),branches=out,closed=all(z[-1] for z in out))

if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((C/'H13SplitReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
